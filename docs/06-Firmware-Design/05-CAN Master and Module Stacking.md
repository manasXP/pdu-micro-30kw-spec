---
tags: [PDU, firmware, CAN, stacking, master-slave, current-sharing, dsPIC33CH, dual-PIM]
created: 2026-02-22
---

# 05 – CAN Master and Module Stacking

> [!note] Scope
> This document covers the **master module firmware**: election, enable sequencing, current redistribution on fault, failover behavior, and diagnostic CAN frames. Each module contains **two CAN nodes** — one on the PFC PIM and one on the DAB PIM — each running CAN on its respective dsPIC33CH **master core**. For CAN physical layer, frame structure, and droop-based current sharing, see [[06-Firmware Architecture]] (dsPIC33CH) §6. For fault classification and severity levels referenced here, see [[03-Fault State Machine and Recovery]].

---

## 1. Dual-PIM Node Addressing

Each physical module contains two Plug-In Modules (PIMs), each with its own dsPIC33CH512MP506:

| PIM | Function | CAN Node ID |
|-----|----------|-------------|
| PFC PIM | Vienna PFC control + module coordination | Module_ID × 2 |
| DAB PIM | DAB DC-DC control | Module_ID × 2 + 1 |

- **Module ID** is set by a 3-bit DIP switch on the PFC board (range 0–4 for 5-module stacking).
- The DAB PIM reads its Module ID from the PFC PIM via the intra-module CAN link at startup.
- Total CAN nodes for a 5-module system: **10** (5 PFC + 5 DAB).

| Module ID | PFC Node ID | DAB Node ID |
|-----------|-------------|-------------|
| 0 | 0x00 | 0x01 |
| 1 | 0x02 | 0x03 |
| 2 | 0x04 | 0x05 |
| 3 | 0x06 | 0x07 |
| 4 | 0x08 | 0x09 |

> [!tip] CAN runs on the master core of EACH PIM
> Both the PFC PIM and DAB PIM dsPIC33CH chips use their master core for CAN-FD. The slave core on each chip is dedicated to real-time PWM control (PFC or DAB respectively). This is a change from the single-controller architecture where one chip handled everything.

---

## 2. Master Election

### 2.1 v1.0 Policy: Static Election

In v1.0 firmware, the master is determined at power-on by hardware configuration:

| Parameter | Value |
|-----------|-------|
| Election method | Lowest Module ID (3-bit DIP switch on PFC board) |
| Master node | **PFC PIM** of the module with the lowest Module ID present on bus |
| Node ID range | 0x00–0x09 (derived from 3-bit Module ID × 2) |
| Dynamic re-election | **Not supported in v1.0** |
| Fallback on master loss | Non-master PIMs derate and shutdown (no auto-promotion) |

The master PFC PIM runs `Master_ModuleControl_Tick()` in addition to its own PFC control. The DAB PIM of the master module is **not** the master — it behaves like any other DAB PIM, receiving commands from its paired PFC PIM.

### 2.2 Discovery Phase

At startup, the master PFC PIM performs a bus scan, collecting responses from **both PFC and DAB nodes** across all modules:

```
Master PFC PIM (Module_ID=0, Node=0x00):
  t=0 ms:    Send DISCOVERY_REQ (broadcast)
  t=0..500:  Collect DISCOVERY_RSP from all PFC and DAB nodes
  t=500 ms:  Build module table, pair PFC+DAB nodes by Module_ID
  t=510 ms:  Send MASTER_ANNOUNCE with module count and node map
```

```c
typedef struct {
    uint8_t  module_id;
    uint8_t  pfc_node_id;
    uint8_t  dab_node_id;
    uint8_t  fw_version_major;
    uint8_t  fw_version_minor;
    uint8_t  hw_revision;
    uint16_t power_rating_w;    /* 30000 for standard module */
    uint8_t  pfc_state;         /* PFC PIM application state */
    uint8_t  dab_state;         /* DAB PIM application state */
    bool     pfc_present;       /* PFC node responded to discovery */
    bool     dab_present;       /* DAB node responded to discovery */
} ModuleInfo_t;

#define MAX_MODULES  5
static ModuleInfo_t g_module_table[MAX_MODULES];
static uint8_t      g_num_modules;
static bool         g_is_master;
```

> [!warning] Incomplete module detection
> If a PFC node responds but its paired DAB node does not (or vice versa), the module is flagged as degraded. A module with only one PIM present cannot deliver power and is excluded from the active pool.

---

## 3. CAN Frame Map

### 3.1 Intra-Module Frames (PFC PIM <-> DAB PIM)

These frames are exchanged between the two PIMs within the **same physical module**. They coordinate PFC and DAB operation without master involvement.

| Message ID | Name | Direction | DLC | Rate | Payload |
|-----------|------|-----------|-----|------|---------|
| 0x500 + Module_ID | PFC_TO_DAB_CMD | PFC PIM -> DAB PIM | 8 | 1 kHz | V_bus (16b), PFC state (8b), DAB enable/disable (8b), fault flags (16b), reserved (16b) |
| 0x510 + Module_ID | DAB_TO_PFC_STATUS | DAB PIM -> PFC PIM | 8 | 1 kHz | V_out (16b), I_out (16b), DAB state (8b), fault flags (16b), reserved (8b) |

**PFC_TO_DAB_CMD (0x500 + Module_ID):**
- The PFC PIM sends this at 1 kHz to its paired DAB PIM.
- Contains the measured DC bus voltage, current PFC state, a DAB enable/disable command, and aggregated PFC fault flags.
- The DAB PIM uses V_bus for its phase-shift control feedforward and the enable flag to gate its output.

**DAB_TO_PFC_STATUS (0x510 + Module_ID):**
- The DAB PIM reports its output voltage, output current, operating state, and any DAB-side fault flags back to the PFC PIM.
- The PFC PIM relays this information to the master via inter-module status frames.

```c
/* Intra-module: PFC -> DAB command (0x500 + Module_ID) */
typedef struct __attribute__((packed)) {
    uint16_t v_bus_mv;        /* DC bus voltage in mV */
    uint8_t  pfc_state;       /* PFC PIM application state */
    uint8_t  dab_enable;      /* 0=disable, 1=enable, 2=soft-start */
    uint16_t fault_flags;     /* PFC-side fault bits */
    uint16_t reserved;
} PfcToDabCmd_t;

/* Intra-module: DAB -> PFC status (0x510 + Module_ID) */
typedef struct __attribute__((packed)) {
    uint16_t v_out_mv;        /* Output voltage in mV */
    uint16_t i_out_ma;        /* Output current in mA */
    uint8_t  dab_state;       /* DAB PIM application state */
    uint16_t fault_flags;     /* DAB-side fault bits */
    uint8_t  reserved;
} DabToPfcStatus_t;
```

### 3.2 Inter-Module Frames (Module <-> Master)

These frames are exchanged between modules on the shared CAN bus. The PFC PIM acts as the communication gateway for each module.

| Message ID | Name | Direction | DLC | Rate | Description |
|-----------|------|-----------|-----|------|-------------|
| 0x100 + PFC_NodeID | PFC_STATUS | PFC PIM -> Master | 8 | 100 Hz | PFC operating status (V_bus, I_in, PFC state, temps) |
| 0x110 + DAB_NodeID | DAB_STATUS | DAB PIM -> Master | 8 | 100 Hz | DAB operating status (V_out, I_out, DAB state, temps) |
| 0x200 | MASTER_CMD | Master -> All | 8 | 100 Hz | I_ref, V_ref, enable/disable, mode |
| 0x300 + PFC_NodeID | PFC_FAULT | PFC PIM -> Master | 8 | On event | PFC fault code, severity, timestamp |
| 0x310 + DAB_NodeID | DAB_FAULT | DAB PIM -> Master | 8 | On event | DAB fault code, severity, timestamp |

> [!note] DAB_STATUS is sent directly by the DAB PIM
> Although the PFC PIM is the module's coordination hub, the DAB PIM sends its own status frame (0x110 + DAB_NodeID) directly on the bus. This reduces latency and avoids bottlenecking the PFC PIM with relay traffic. The master correlates PFC and DAB status by Module_ID.

### 3.3 Bus Load Analysis

At 2 Mbps data rate (CAN-FD), with 5 modules (10 nodes):

| Frame Type | Count | Rate | Bits/frame (est.) | Bandwidth |
|-----------|-------|------|--------------------|-----------|
| PFC_TO_DAB_CMD | 5 | 1 kHz | ~130 | 650 kbps |
| DAB_TO_PFC_STATUS | 5 | 1 kHz | ~130 | 650 kbps |
| PFC_STATUS | 5 | 100 Hz | ~130 | 65 kbps |
| DAB_STATUS | 5 | 100 Hz | ~130 | 65 kbps |
| MASTER_CMD | 1 | 100 Hz | ~130 | 13 kbps |
| Fault + Diag | ~10 | ~10 Hz avg | ~130 | 13 kbps |
| **Total** | | | | **~700 kbps** |

**Bus utilization: ~35% at 2 Mbps.** This leaves comfortable headroom for burst traffic (fault events, diagnostics, discovery).

> [!tip] Intra-module frames dominate bus load
> The 1 kHz intra-module frames (PFC<->DAB) account for ~93% of periodic traffic. If bus load becomes a concern, these could be moved to a dedicated secondary CAN bus or reduced to 500 Hz with minimal control impact.

---

## 4. Master State Machine

The master PFC PIM runs an additional FSM layered on top of the application state machine (see [[01-Application State Machine]]).

```
                    +-------------+
                    |    INIT     |  (500 ms bus discovery)
                    +------+------+
                           | discovery complete
                           v
                    +--------------+
                    |  ENABLE_SEQ  |  (sequential module startup)
                    +------+-------+
                           | all modules in RUN
                           v
                    +-------------+
                    |     RUN     |  (normal current sharing)
                    +------+------+
                           | module fault detected
                           v
                    +--------------+
                    |  FAULT_MGMT  |  (redistribute, notify upstream)
                    +------+-------+
                           | redistributed OR capacity exceeded
                           v
                    +-------------+      +------------+
                    |     RUN     |  OR  |  SHUTDOWN   | (if total capacity < demand)
                    +-------------+      +------------+
```

### 4.1 Master FSM States

| State | Duration | Actions |
|-------|----------|---------|
| INIT | 500 ms | Broadcast DISCOVERY_REQ, collect responses from all PFC and DAB nodes, build paired module table |
| ENABLE_SEQ | ~1.2 s (200 ms x N modules, PFC then DAB per module) | Send ENABLE_CMD to PFC PIMs sequentially; each PFC PIM enables its DAB PIM via intra-module CAN |
| RUN | Indefinite | Broadcast I_ref/V_ref every 10 ms, monitor PFC and DAB status, compute I_avg |
| FAULT_MGMT | < 100 ms | Redistribute current, notify charger controller, log event |
| SHUTDOWN | ~2 s | Sequential disable (LIFO), notify upstream |

---

## 5. Module Enable/Disable Sequencing

### 5.1 Enable Sequence (Ramp-Up)

Modules are enabled one at a time with 200 ms spacing. Within each module, the **PFC PIM is enabled first**, which then enables its DAB PIM via the intra-module CAN link (0x500 + Module_ID with `dab_enable=1`).

```
Time (ms)  0     200    400    600    800   1000   1200
           |      |      |      |      |      |      |
Mod 0 PFC  +--EN--+--SS--+-RUN--+------+------+------+
Mod 0 DAB  |      +--EN--+--SS--+-RUN--+------+------+
Mod 1 PFC  |      |      +--EN--+--SS--+-RUN--+------+
Mod 1 DAB  |      |      |      +--EN--+--SS--+-RUN--+
Mod 2 PFC  |      |      |      |      +--EN--+--SS--+-RUN--
Mod 2 DAB  |      |      |      |      |      +--EN--+--SS--+-RUN--
  ...      |      |      |      |      |      |      |
           +------+------+------+------+------+------+
                   Total: ~2.5 s for 5 modules (PFC+DAB pairs)
```

Each PFC PIM goes through `PLL_LOCK -> SOFT_START_PFC -> RUN`, then commands its DAB PIM to start. The DAB PIM performs its own `SOFT_START_DAB -> RUN` sequence using a phase-shift (phi) ramp. The master waits for **both** the PFC and DAB PIMs of a module to report `RUN` before enabling the next module.

### 5.2 Disable Sequence (Ramp-Down)

Modules are disabled in **LIFO order** (last enabled, first disabled). Within each module, the **DAB PIM is disabled first** (via intra-module CAN `dab_enable=0`), then the PFC PIM shuts down.

| Rule | Value | Rationale |
|------|-------|-----------|
| Disable order | LIFO (highest Module ID first) | Deterministic, avoids contactor wear |
| Intra-module order | DAB first, then PFC | DAB must stop drawing from DC bus before PFC shuts down |
| Minimum on-time | 30 s | Contactor lifecycle (100,000 cycles) |
| Power threshold for disable | P_total < (N-1) x P_rated x 0.85 | 15% hysteresis to prevent module toggling |
| Power threshold for enable | P_total > (N-1) x P_rated x 0.95 | Enable when approaching capacity |

### 5.3 Module Selection Algorithm

```c
void Master_ModuleSelection(float p_demand_w)
{
    uint8_t n_needed = (uint8_t)ceilf(p_demand_w / P_MODULE_RATED);
    if (n_needed > g_num_modules) n_needed = g_num_modules;
    if (n_needed < 1) n_needed = 1;

    /* Enable: lowest Module ID first (sends to PFC PIM, which cascades to DAB) */
    for (uint8_t i = 0; i < n_needed; i++) {
        if (g_module_table[i].pfc_state != APP_RUN &&
            g_module_table[i].pfc_present && g_module_table[i].dab_present) {
            if (Module_OnTime(i) == 0 || Module_OnTime(i) > 30000) {
                CAN_SendEnableCmd(g_module_table[i].pfc_node_id);
            }
        }
    }

    /* Disable: highest Module ID first (LIFO), sends to PFC PIM */
    for (int8_t i = g_num_modules - 1; i >= (int8_t)n_needed; i--) {
        if (g_module_table[i].pfc_state == APP_RUN) {
            if (Module_OnTime(i) > 30000) {  /* 30 s min on-time */
                CAN_SendDisableCmd(g_module_table[i].pfc_node_id);
                /* PFC PIM will disable DAB PIM first, then itself */
            }
        }
    }
}
```

---

## 6. Current Redistribution on Fault

When a module reports a fault (from either its PFC or DAB PIM), the master redistributes its current share among remaining healthy modules.

### 6.1 Worked Example: 5 -> 4 Modules

**Initial state:** 5 modules, 100 A total (20 A each), V_out = 750 V

```
Event: Module 4 DAB PIM reports FAULT_DAB_OCP (critical)
       -> PFC PIM of Module 4 receives via intra-module CAN
       -> PFC PIM disables own output, reports MODULE_FAULT to master

Step 1: Master receives PFC_FAULT from Module 4 PFC PIM (Node 0x08)
  - Module 4 pfc_state -> FAULT, dab_state -> FAULT
  - N_active: 5 -> 4

Step 2: Capacity check
  - Remaining capacity: 4 x 100 A = 400 A (max)
  - Required current: 100 A (current demand)
  - 100 A / 400 A = 25% utilization -> OK

Step 3: Redistribute
  - New I_ref per module: 100 A / 4 = 25 A each
  - delta_I per module: +5 A (25% increase)
  - Ramp time: apply over 100 ms (50 A/s ramp rate)

Step 4: Notify charger controller
  - Send PDU_Fault frame: fault_type=DAB_OCP, module_id=4
  - Update PDU_Status: N_active=4, P_available=120 kW
```

### 6.2 Capacity Exceeded Scenario

If the remaining modules cannot supply the demanded current:

```
Event: Module 3 also faults (3 modules remain)

Remaining capacity: 3 x 100 A = 300 A
Demanded current: 133 A at 750 V (100 kW session)

300 A > 133 A -> still OK, but power limited to 90 kW

If demand were 400 A at 375 V (150 kW session):
  300 A < 400 A -> OVER-CAPACITY
  Action: Notify charger controller to renegotiate with vehicle
          (reduce I_target to 300 A via OCPP/ISO 15118)
```

### 6.3 Redistribution Pseudocode

```c
void Master_Redistribute(void)
{
    /* Count active modules (both PFC and DAB in RUN or DERATE) */
    uint8_t n_active = 0;
    for (uint8_t i = 0; i < g_num_modules; i++) {
        if ((g_module_table[i].pfc_state == APP_RUN ||
             g_module_table[i].pfc_state == APP_DERATE) &&
            (g_module_table[i].dab_state == APP_RUN ||
             g_module_table[i].dab_state == APP_DERATE)) {
            n_active++;
        }
    }

    if (n_active == 0) {
        /* All modules faulted -- emergency shutdown */
        CAN_SendUpstream_SystemFault();
        return;
    }

    /* Calculate new per-module reference */
    float i_total = g_charger_setpoint.i_target;
    float i_per_module = i_total / (float)n_active;

    /* Check capacity */
    float i_max_total = (float)n_active * I_MODULE_MAX;
    if (i_total > i_max_total) {
        /* Over-capacity: clamp and notify */
        i_per_module = I_MODULE_MAX;
        CAN_SendUpstream_CapacityReduced(i_max_total);
    }

    /* Broadcast updated setpoint (received by PFC PIMs) */
    g_master_cmd.i_ref = i_per_module;
    CAN_BroadcastCommand(&g_master_cmd);

    /* Log redistribution event */
    EventLog_Write(EVT_REDISTRIBUTE, n_active, i_per_module);
}
```

---

## 7. Failover Behavior (v1.0)

### 7.1 Non-Master PIM Behavior on Master Loss

| Elapsed Time | PFC PIM Action | DAB PIM Action |
|-------------|---------------|---------------|
| 0-50 ms | Normal operation (within CAN jitter budget) | Normal (receiving intra-module frames from own PFC PIM) |
| 50 ms | Derate to 50% rated current | Receives derate command via intra-module CAN |
| 200 ms | Controlled shutdown (SHUTDOWN state) | Receives disable via intra-module CAN, shuts down |

### 7.2 No Auto-Promotion (v1.0 Limitation)

In v1.0, if the master PFC PIM fails, no other PFC PIM promotes itself to master. This is a deliberate simplification:
- Avoids split-brain scenarios
- Simplifies CAN arbitration
- Master module should be physically accessible for replacement

> [!warning] v2.0 consideration
> Future firmware should implement master auto-promotion: second-lowest Module ID PFC PIM takes over after 500 ms master absence, re-discovers remaining modules (both PFC and DAB nodes), and resumes operation. This requires a consensus protocol to prevent split-brain.

### 7.3 Intra-Module Failover

If a DAB PIM loses communication with its paired PFC PIM (intra-module CAN timeout):
- DAB PIM enters SHUTDOWN after 50 ms timeout (no PFC_TO_DAB_CMD received)
- The module is effectively offline

If a PFC PIM detects its paired DAB PIM is unresponsive (no DAB_TO_PFC_STATUS for 50 ms):
- PFC PIM reports MODULE_FAULT to master
- PFC PIM disables its own output (cannot deliver power without DAB)

### 7.4 Master Self-Monitoring

The master PFC PIM monitors its own health. If the master's PFC power stage faults, it continues running the master FSM (CAN coordination) while its own power outputs are disabled:

```c
void Master_SelfFault(uint8_t fault_id)
{
    /* Disable own power stage (PFC PIM) */
    Fault_Enter(fault_id);

    /* Notify own DAB PIM to shut down via intra-module CAN */
    IntraModule_SendDabDisable();

    /* Continue master role -- redistribute among remaining modules */
    g_module_table[g_self_module_id].pfc_state = APP_FAULT;
    g_module_table[g_self_module_id].dab_state = APP_FAULT;
    Master_Redistribute();

    /* Master FSM continues running in main loop */
    /* (CAN broadcast, module monitoring still active) */
}
```

---

## 8. CAN-FD Peripheral Configuration (dsPIC33CH)

The dsPIC33CH CAN-FD module is used for all inter-module and intra-module communication. CAN runs on the **master core** of each PIM's dsPIC33CH. The peripheral configuration is identical on both PFC and DAB PIMs.

### 8.1 Key Registers

| Register | Purpose |
|----------|---------|
| C1CON | CAN-FD module enable, operating mode, bit-rate switching |
| C1NBTCFG | Nominal bit timing (500 kbit/s arbitration phase) |
| C1DBTCFG | Data bit timing (2 Mbit/s data phase for FD frames) |
| C1FIFOCON | TX/RX FIFO configuration, depth, payload size |
| C1FLTCON | Acceptance filter configuration per FIFO |

### 8.2 Initialization Outline

```c
void CAN_FD_Init(void)
{
    /* Request configuration mode */
    C1CONbits.REQOP = 0x04;         /* Configuration mode */
    while (C1CONbits.OPMOD != 0x04);

    /* Nominal bit rate: 500 kbit/s (arbitration phase) */
    C1NBTCFG = 0x003E0F0F;         /* BRP=0, TSEG1=62, TSEG2=15, SJW=15 */

    /* Data bit rate: 2 Mbit/s (FD data phase) */
    C1DBTCFG = 0x00020303;         /* BRP=0, TSEG1=14, TSEG2=3, SJW=3 */

    /* Enable bit-rate switching and FD mode */
    C1CONbits.BRSDIS = 0;          /* BRS enabled */
    C1CONbits.STEF = 0;            /* No TX event FIFO */
    C1CONbits.TXQEN = 1;           /* Enable TX queue */

    /* Configure TX FIFO (FIFO 1) */
    C1FIFOCON1bits.TXEN = 1;       /* TX direction */
    C1FIFOCON1bits.PLSIZE = 0x07;  /* 64-byte payload (FD) */
    C1FIFOCON1bits.FSIZE = 7;      /* 8 messages deep */

    /* Configure RX FIFO (FIFO 2) with acceptance filter */
    C1FIFOCON2bits.TXEN = 0;       /* RX direction */
    C1FIFOCON2bits.PLSIZE = 0x07;  /* 64-byte payload */
    C1FIFOCON2bits.FSIZE = 15;     /* 16 messages deep */

    /* Switch to normal (FD) mode */
    C1CONbits.REQOP = 0x00;        /* Normal mode */
    while (C1CONbits.OPMOD != 0x00);
}
```

---

## 9. Diagnostic CAN Frames

Extended frames for commissioning, debugging, and field service.

### 9.1 Frame Definitions

| Message ID | Name | Direction | DLC | Rate |
|-----------|------|-----------|-----|------|
| 0x700 + NodeID | DISCOVERY_REQ | Master -> All | 0 | On demand |
| 0x710 + NodeID | DISCOVERY_RSP | PFC/DAB PIM -> Master | 8 | On demand |
| 0x720 + NodeID | FAULT_LOG_REQ | Master -> PFC/DAB PIM | 2 | On demand |
| 0x730 + NodeID | FAULT_LOG_RSP | PFC/DAB PIM -> Master | 8 | On demand (multi-frame) |
| 0x740 + NodeID | FW_VERSION_REQ | Master -> PFC/DAB PIM | 0 | On demand |
| 0x750 + NodeID | FW_VERSION_RSP | PFC/DAB PIM -> Master | 8 | On demand |
| 0x760 + NodeID | CAL_DATA_REQ | Master -> PFC/DAB PIM | 2 | On demand |
| 0x770 + NodeID | CAL_DATA_RSP | PFC/DAB PIM -> Master | 8 | On demand |
| 0x780 | DIAG_CLEAR_FAULTS | Master -> All | 1 | On demand |

> [!note] NodeID in diagnostic frames
> Diagnostic frames use the individual PIM node ID (PFC or DAB). The master can query either PIM independently. For example, `FAULT_LOG_REQ` to Node 0x05 queries the DAB PIM of Module 2.

### 9.2 Fault Log Read-Out Protocol

```
Master PFC PIM                      DAB PIM (Module 2, Node 0x05)
  |                                     |
  +-- FAULT_LOG_REQ (start_idx=0) ----> |
  |                                     |
  | <-- FAULT_LOG_RSP (entries 0-3) --  |  (4 x 12 bytes, fragmented)
  | <-- FAULT_LOG_RSP (entries 4-7) --  |
  | <-- FAULT_LOG_RSP (entries 8-11) -- |
  | <-- FAULT_LOG_RSP (count=0, END) -- |  (no more entries)
  |                                     |
```

Each response carries up to 4 `FaultLogEntry_t` entries (48 bytes). CAN-FD data phase (64-byte payload) accommodates this; for classic CAN 2.0 (8-byte payload), entries are sent one per frame.

### 9.3 FW Version Response

```c
/* FW_VERSION_RSP payload (8 bytes) */
typedef struct __attribute__((packed)) {
    uint8_t  fw_major;       /* e.g., 1 */
    uint8_t  fw_minor;       /* e.g., 0 */
    uint16_t fw_build;       /* e.g., 142 */
    uint8_t  hw_revision;    /* PCB revision (A=1, B=2, ...) */
    uint8_t  node_id;        /* PFC or DAB node ID */
    uint8_t  pim_type;       /* 0=PFC, 1=DAB */
    uint8_t  module_id;      /* Physical module ID (0-4) */
} FwVersionRsp_t;
```

---

## 10. Stacking Startup Timing Diagram

Complete system startup from AC power-on to 150 kW delivery (5 modules, 10 nodes):

```
Time (s) 0    0.5    1.0    1.5    2.0    2.5    3.0    3.5    4.0    4.5    5.0
         |     |      |      |      |      |      |      |      |      |      |
Master   +-INIT+-DISC-+                                                        |
         |     |500ms |                                                        |
         |     |      +--ENABLE_SEQ (PFC first, then DAB per module)--------+  |
         |     |      |                                                     |  |
Mod0 PFC |     |      +-EN--+-PLL-+-SS--+-RUN---+                           |  |
Mod0 DAB |     |      |     |     |     +-EN-+SS+-RUN---+                   |  |
Mod1 PFC |     |      |     |     |     |    +-EN+-PLL-+-SS--+-RUN--+       |  |
Mod1 DAB |     |      |     |     |     |    |   |     |     +-EN+SS+-RUN-+ |  |
Mod2 PFC |     |      |     |     |     |    |   |     |     |   +-EN+-PLL+-SS-+RUN
Mod2 DAB |     |      |     |     |     |    |   |     |     |   |   |    +-EN+SS+RUN
  ...    |     |      |     |     |     |    |   |     |     |   |   |    |   |  |
         +-----+------+-----+-----+-----+----+---+-----+----+---+---+----+---+--+
                Total system startup: ~5 s for 5 modules (10 PIMs)
                (PFC starts first, then enables DAB via intra-module CAN)
```

---

## 11. Pseudocode: `Master_ModuleControl_Tick()`

Called at 100 Hz (10 ms) from main loop when `g_is_master == true`. Runs on the master core of the master module's **PFC PIM** dsPIC33CH.

```c
typedef enum {
    MASTER_INIT       = 0,
    MASTER_ENABLE_SEQ = 1,
    MASTER_RUN        = 2,
    MASTER_FAULT_MGMT = 3,
    MASTER_SHUTDOWN   = 4,
} MasterState_t;

static MasterState_t g_master_state = MASTER_INIT;
static uint8_t       g_enable_idx;

void Master_ModuleControl_Tick(void)
{
    uint32_t now = TMR1_CounterGet();  /* dsPIC Timer1 tick (1 ms) */

    /* Process incoming status frames from all PFC and DAB nodes */
    Master_ProcessStatusFrames();

    switch (g_master_state) {

    case MASTER_INIT:
        /* Discovery phase: broadcast and collect from all PIMs */
        if (!g_discovery_sent) {
            CAN_SendDiscoveryReq();
            g_discovery_sent = true;
            g_discovery_start = now;
        }
        if ((now - g_discovery_start) >= 500) {
            g_num_modules = Master_BuildModuleTable();  /* pair PFC+DAB by Module_ID */
            if (g_num_modules > 0) {
                g_enable_idx = 0;
                g_master_state = MASTER_ENABLE_SEQ;
            }
        }
        break;

    case MASTER_ENABLE_SEQ:
        /* Enable modules one by one, 200 ms apart */
        /* Send enable to PFC PIM; PFC PIM cascades to DAB PIM internally */
        if (g_enable_idx < g_num_modules) {
            ModuleInfo_t *m = &g_module_table[g_enable_idx];
            if (m->pfc_state == APP_STANDBY && m->pfc_present && m->dab_present) {
                CAN_SendEnableCmd(m->pfc_node_id);
                m->pfc_state = APP_PLL_LOCK;  /* expected next state */
            } else if (m->pfc_state == APP_RUN && m->dab_state == APP_RUN) {
                /* Both PIMs running, enable next module after 200 ms */
                g_enable_idx++;
                g_enable_timer = now;
            }
            /* Wait 200 ms between modules */
            if (g_enable_idx > 0 && (now - g_enable_timer) < 200) {
                break;  /* wait */
            }
        } else {
            /* All modules running */
            g_master_state = MASTER_RUN;
        }
        break;

    case MASTER_RUN:
        /* Normal operation: broadcast setpoints every 10 ms */
        Master_ComputeCurrentSharing();
        CAN_BroadcastCommand(&g_master_cmd);
        Master_ModuleSelection(g_charger_setpoint.p_demand);

        /* Check for module faults (either PFC or DAB PIM) */
        for (uint8_t i = 0; i < g_num_modules; i++) {
            bool pfc_faulted = (g_module_table[i].pfc_state == APP_FAULT &&
                                g_module_table[i].pfc_prev_state != APP_FAULT);
            bool dab_faulted = (g_module_table[i].dab_state == APP_FAULT &&
                                g_module_table[i].dab_prev_state != APP_FAULT);
            if (pfc_faulted || dab_faulted) {
                g_master_state = MASTER_FAULT_MGMT;
                break;
            }
        }
        break;

    case MASTER_FAULT_MGMT:
        Master_Redistribute();
        /* Return to RUN (with fewer modules) or SHUTDOWN */
        uint8_t n_active = Master_CountActive();
        if (n_active > 0) {
            g_master_state = MASTER_RUN;
        } else {
            g_master_state = MASTER_SHUTDOWN;
            CAN_SendUpstream_SystemFault();
        }
        break;

    case MASTER_SHUTDOWN:
        /* Disable modules in LIFO order (send to PFC PIM, which disables DAB first) */
        for (int8_t i = g_num_modules - 1; i >= 0; i--) {
            if (g_module_table[i].pfc_state == APP_RUN) {
                CAN_SendDisableCmd(g_module_table[i].pfc_node_id);
                break;  /* one at a time */
            }
        }
        if (Master_CountActive() == 0) {
            CAN_SendUpstream_SystemOff();
        }
        break;
    }
}
```

---

## References

- [[06-Firmware Architecture]] (dsPIC33CH) -- CAN physical layer (section 6.1), frame structure (section 6.2), current sharing strategy (section 6.3)
- [[01-Application State Machine]] -- State definitions, CAN timeout transitions (this sub-folder)
- [[03-Fault State Machine and Recovery]] -- Fault severity classification, fault log structure (this sub-folder)

---

## Revision History

| Rev | Date | Author | Changes |
|-----|------|--------|---------|
| 0.1 | 2026-02-22 | Manas Pradhan | Initial draft -- static master, 5-module stacking |
| 0.2 | 2026-02-23 | Manas Pradhan | Migrate STM32G474RE -> dsPIC33CH512MP506: CAN-FD peripheral registers (C1CON, C1NBTCFG, C1DBTCFG), Timer1 tick, DAB phi-ramp startup (~4 s for 5 modules), master core assignment |
| 0.3 | 2026-02-26 | Manas Pradhan | Dual-PIM architecture: 2 nodes/module (PFC+DAB PIMs), 3-bit DIP addressing (10 nodes for 5 modules), intra-module CAN frames (0x500/0x510 at 1 kHz), separate inter-module PFC_STATUS/DAB_STATUS/PFC_FAULT/DAB_FAULT frame IDs, PFC-first enable sequencing, bus load analysis (35% at 2 Mbps), ModuleInfo_t with paired PFC/DAB state tracking |
