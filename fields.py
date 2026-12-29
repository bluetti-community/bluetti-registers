from typing import Any

# b_ver_count (51210): how many of the 4 MCU version slots at b_ver_1-4
# (51211-51218) are actually valid - confirmed by BLUETTI support directly
# ("for Balco260, typically only slot 1 is valid"), not previously mapped.
AMOUNT_FIELDS = [
    "d_num_inverters",
    "d_num_battery_packs",
    "b_cycle_count",
    "b_cell_count",
    "b_ntc_count",
    "b_ver_count",
]

BATTERY_SOC = [
    "b_soc_total",
    "b_soc",
]

BATTERY_SOH = [
    "b_soh_total",
    "b_soh",
]

ENUM_FIELDS = [
    "d_inverter_status",
    "d_inverter_warning",
    "d_inverter_fault",
    "d_inverter_1_status",
    "d_inverter_2_status",
    "d_inverter_3_status",
]

# Confirmed by the official Cassandra Protocol register list (BalcoXX/EBOX sheets).
PACK_TIME_FIELDS = [
    "b_time_to_full_total",
    "b_time_to_empty_total",
    "b_time_to_full",
    "b_time_to_empty",
]

PHASE_COUNT_FIELDS = [
    "d_phase_count",
    "ac_phase_count",
    "d_inverter_phase_count",
]

# Bitmap/status registers the official sheet documents the address for but not a
# decoded bit/value meaning for - same "raw uint, decode later" treatment this
# schema already gives d_inverter_warning/d_inverter_fault.
UNDECODED_BITMAP_FIELDS = [
    "b_protect",
    "b_error",
    "b_alarm_residential",
    "b_alarm_portable",
    "d_online_component",
    "d_alarm_status",
    "d_op_mod_connect",
]

# SunSpec/DER-style status enums (EP2000's EMS/grid-export block) - addresses are
# confirmed, but the value sets are complex/model-specific enough that this schema
# doesn't attempt to name them yet, same reasoning as UNDECODED_BITMAP_FIELDS.
UNDECODED_STATUS_FIELDS = [
    "d_operational_mode_status",
    "d_connection_status",
    "d_inverter_der_status",
    "d_local_control_mode_status",
    "d_storage_mode_status",
]

# EP2000's rated-capacity/EMS-control block - diagnostic/config values, not live
# telemetry, even where they happen to share a power-like unit with a real sensor.
EP2000_DIAGNOSTIC_FIELDS = [
    "d_rated_p_max",
    "d_rated_p_max_continuous",
    "d_rated_va_max_continuous",
    "d_rated_var_max_continuous",
    "d_rated_var_max_continuous_neg",
    "d_rated_pf_min_over_excited",
    "d_rated_pf_min_under_excited",
    "d_rated_v",
    "d_rated_f",
    "d_reactive_p_total",
    "d_apparent_p_total",
]

# Register count per field, for every new field whose official register count is
# not 1 - content type alone doesn't otherwise convey this (see field.json's own
# description of "length": "Data length if not set by content type"), the same
# reason d_inverter_warning/d_inverter_fault already set it explicitly. Fields
# with content "string" already carry their own length (set inline below/in the
# match block) and aren't repeated here.
MULTI_REGISTER_FIELD_LENGTHS: dict[str, int] = {
    # Confirmed against the official Cassandra register list
    # (bluetti-official/bluetti-modbus-tcp-slave's own
    # doc/Bluetti-Open-Modbus-TCP-register-list.xlsx, "BalcoXX" sheet,
    # "Inverter Summary Information" block, 50002-50020) - every one of
    # these was previously silently truncated to 1 register (the generic
    # "_p"/"_e" suffix rules' own uint16 default), since a bare `length=2`
    # here only reaches ENUM/STRING fields - get_type() in bluetti-modbus's
    # import.py also needs WIDE_UINT_FIELDS/WIDE_INT_FIELDS entries for
    # these, or the wider length is dropped there too.
    "ac_o_p_total": 2,
    "pv_i_p_total": 2,
    "g_i_p_total": 2,
    "d_inverter_total": 2,
    "pv_ac_p": 2,
    "ac_o_e_total": 2,
    "pv_i_e_total": 2,
    "g_i_e_total": 2,
    "g_o_e_total": 2,
    "pv_ac_e": 2,
    "g_i_p_local": 2,
    "ac_o_p_local": 2,
    "pv_i_p_local": 2,
    "pv_ac_p_local": 2,
    "g_i_e_local": 2,
    "g_o_e_local": 2,
    "ac_o_e_local": 2,
    "pv_i_e_local": 2,
    "pv_ac_e_local": 2,
    "b_serial": 4,
    "b_ver_1": 2,
    "b_ver_2": 2,
    "b_ver_3": 2,
    "b_ver_4": 2,
    "b_protect": 2,
    "b_error": 3,
    "b_alarm_portable": 2,
    "d_reactive_p_total": 2,
    "d_apparent_p_total": 2,
    "b_p": 2,
    "d_rated_p_max": 2,
    "d_rated_p_max_continuous": 2,
    "d_rated_va_max_continuous": 2,
    "d_rated_var_max_continuous": 2,
    "d_rated_var_max_continuous_neg": 2,
    "d_rated_pf_min_over_excited": 2,
    "d_rated_pf_min_under_excited": 2,
    "g_1_p_active": 2,
    "g_2_p_active": 2,
    "g_3_p_active": 2,
    "g_1_p_reactive": 2,
    "g_2_p_reactive": 2,
    "g_3_p_reactive": 2,
    "g_1_p_apparent": 2,
    "g_2_p_apparent": 2,
    "g_3_p_apparent": 2,
    "d_inverter_1_p_active_internal": 2,
    "d_inverter_2_p_active_internal": 2,
    "d_inverter_3_p_active_internal": 2,
    "d_p_active_target_l1": 2,
    "d_p_active_target_l2": 2,
    "d_p_active_target_l3": 2,
    "d_p_reactive_target_l1": 2,
    "d_p_reactive_target_l2": 2,
    "d_p_reactive_target_l3": 2,
    "d_p_apparent_target_l1": 2,
    "d_p_apparent_target_l2": 2,
    "d_p_apparent_target_l3": 2,
    "d_export_limit": 2,
    "d_storage_set_point": 2,
    "d_op_mod_gen_lim_w": 2,
    "d_op_mod_load_lim_w": 2,
}


# Per-(com, device, field) overrides for a field name that means the same
# thing across devices but is encoded differently on one of them - the
# generic rules above (and the match block below) only key off the field
# name, with no device context, so a genuine per-device encoding difference
# can't be expressed there without also changing every other device sharing
# that name. Keyed on `com` too, not just `device`: AC500 could in principle
# have a separately-confirmed bluetooth.csv entry sharing the same device
# name and field names as its modbus-tcp one - without `com` in the key, an
# override meant for one scan would silently also rewrite the other.
#
# Confirmed on AC500's modbus-tcp profile (community-contributed real-
# hardware testing, not yet confirmed by BLUETTI support directly - see
# bluetti-official/bluetti-modbus-tcp-slave#5):
# - d_ver_arm/d_ver_dsp: 2-part "major*100 + minor" firmware version,
#   unlike Balco260/EP2000's confirmed 3-part "major*10000 + minor*100 +
#   patch" for the same field names (dotted_version()'s own "version"
#   content type) - verified against independent samples matching the
#   BLUETTI app's reported ARM/DSP versions exactly.
# - g_i_f: grid frequency scales by 0.01 on AC500, not Balco260's 0.1 (the
#   generic "_f" suffix rule's default) - a real AC500 reading of 5003
#   decoded to 500.3 Hz (physically impossible) with the Balco260 scale;
#   0.01 gives 50.03 Hz, confirmed against the real 50 Hz grid frequency at
#   the same site.
# - g_i_p_local/ac_o_p_local/pv_i_p_local/pv_i_e_local: reverted to a single
#   register (content "uint16", not the generic "uint" + length=2 these
#   names get on Balco260/EP2000, where BLUETTI support confirmed all 4
#   MULTI_REGISTER_FIELD_LENGTHS names genuinely span 2 registers). AC500
#   timed out reading g_i_p_local (2 registers) on real hardware the very
#   first time this width was tried there - the register at +1 is not
#   confirmed to exist on AC500 the way it does on Balco260, despite the
#   shared field name. Reverted for all 4 pending that confirmation.
# - d_inverter_type: the 2 ASCII bytes within each register are swapped
#   compared to Balco260 ("string_swapped" content, not "string") - a real
#   AC500 decoded to "CA05 0" with Balco260's byte order, matching exactly
#   what its real, confirmed value ("AC500") becomes when re-encoded with
#   each register's first character in the high byte instead of the low
#   byte. Balco260's own d_inverter_type ("Balco260") already decodes
#   correctly with the existing byte order, so this is a real per-device
#   difference, not a universal fix.
#
# d_serial and d_inverter_total are deliberately NOT here: an earlier AC500
# beta override forced d_serial to a single register, which was wrong (it's
# genuinely 4 registers like every other device's "serial" content, no
# swapping needed - the generic "_serial" suffix rule's default already
# works); and d_inverter_total was removed from AC500 entirely rather than
# guess a width/sign fix without a verified single-active-inverter test
# (see bluetti-official/bluetti-modbus-tcp-slave#5's later comments).
DEVICE_FIELD_OVERRIDES: dict[tuple[str, str, str], dict[str, Any]] = {
    ("m", "AC500", "d_ver_arm"): {"content": "version2"},
    ("m", "AC500", "d_ver_dsp"): {"content": "version2"},
    ("m", "AC500", "g_i_f"): {"scale": 0.01},
    ("m", "AC500", "g_i_p_local"): {"content": "uint16", "length": 1},
    ("m", "AC500", "ac_o_p_local"): {"content": "uint16", "length": 1},
    ("m", "AC500", "pv_i_p_local"): {"content": "uint16", "length": 1},
    ("m", "AC500", "pv_i_e_local"): {"content": "uint16", "length": 1},
    ("m", "AC500", "d_inverter_type"): {"content": "string_swapped"},
    # Previously hand-edited into ac500.json after generation (#13's beta
    # rounds, #26), so every regeneration silently undid them - stated here
    # so the generator reproduces what real hardware confirmed:
    # - ac_o_p_total/pv_i_p_total/g_i_p_total are single registers (a
    #   3-run register scan never saw the "+1" register answer, and reading
    #   the pair as a block times out - bluetti-official/bluetti-modbus-tcp-slave#5);
    # - g_i_switch is not a functional switch (stuck at 1, #26), so it
    #   carries no writeable flag.
    ("m", "AC500", "ac_o_p_total"): {"content": "uint16", "length": 1},
    ("m", "AC500", "pv_i_p_total"): {"content": "uint16", "length": 1},
    ("m", "AC500", "g_i_p_total"): {"content": "int16", "length": 1},
    ("m", "AC500", "g_i_switch"): {"writeable": False},
    # b_soc_low/b_soc_high (57016/57017): the lower/upper SOC limits of the
    # app's "Customized UPS" mode, read 30/80 on a real AC500 (#13,
    # 2026-09-20, @ItsMe00007) - below the lower one the unit goes to AC
    # passthrough to keep a reserve, at the upper one it stops charging
    # from the grid and leaves the rest to PV. Read-only: a write is refused
    # with "illegal data address" (#13), as on an EP500Pro.
    ("m", "AC500", "b_soc_low"): {"writeable": False},
    ("m", "AC500", "b_soc_high"): {"writeable": False},
    # AC200L (profile name = the device's own d_inverter_type string; confirmed
    # on one real unit, 2026-09-17, bluetti-community/bluetti-modbus#76 by
    # @awrede): every value cross-checked live against the same unit's BLE
    # readings (bluetti_bt). Same encoding family as AC500 for the version,
    # type-string and single-register "(Single)" fields; two scales differ
    # from AC500 at the same addresses:
    # - b_v_total: raw 5409 is 54.09 V (a single ~51.2 V-nominal pack near
    #   full), not AC500's 540.9 V - scale 0.01.
    # - b_c_total: NOT the same - 0.1, the same as every other device at
    #   that address. Read on a second AC200L while its Transfer Hub
    #   charged it at 810 W from the grid: raw 144 next to b_v_total's
    #   52.68 V is 14.4 A, i.e. 759 W into the pack, 94 % of what the grid
    #   was delivering. At 0.01 it would be 1.44 A - 76 W - with the other
    #   734 W going nowhere. The 0.01 here was carried over from
    #   b_v_total's block while no unit had ever been seen with current
    #   flowing (#31).
    # g_i_f is deliberately absent: raw 599 was 59.9 Hz against BLE's 59.90,
    # i.e. the generic "_f" default of 0.1 - AC500's 0.01 is the exception.
    # b_soc_low/b_soc_high read 20/80 matching BLE's soc_low/soc_high but
    # were not tested for writing, and the owner asked for them to stay
    # read-only (battery protection thresholds) - "writeable": False is
    # honoured below by dropping the key.
    # The three power totals are single registers here as on AC500 (read
    # that way against the BLE readings; the "+1" register of the generic
    # 2-register widening is unconfirmed on both) - stated in the schema so
    # a consumer needs no device-specific knowledge to read them right.
    ("m", "AC200L", "ac_o_p_total"): {"content": "uint16", "length": 1},
    ("m", "AC200L", "pv_i_p_total"): {"content": "uint16", "length": 1},
    ("m", "AC200L", "g_i_p_total"): {"content": "int16", "length": 1},
    ("m", "AC200L", "d_ver_arm"): {"content": "version2"},
    ("m", "AC200L", "d_ver_dsp"): {"content": "version2"},
    ("m", "AC200L", "g_i_p_local"): {"content": "uint16", "length": 1},
    ("m", "AC200L", "ac_o_p_local"): {"content": "uint16", "length": 1},
    ("m", "AC200L", "pv_i_p_local"): {"content": "uint16", "length": 1},
    ("m", "AC200L", "pv_i_e_local"): {"content": "uint16", "length": 1},
    ("m", "AC200L", "d_inverter_type"): {"content": "string_swapped"},
    ("m", "AC200L", "b_v_total"): {"scale": 0.01},
    # Balco500: the pack temperature (51224) is degrees C plus 40, as on the
    # EP2000: 65 on one unit at room temperature, 54 on another in an
    # unheated garage with 8 C outside (#68).
    ("m", "Balco500", "b_t_avg"): {"unit": "°C", "offset": -40},
    # Balcotrans (the Balco Transfer Hub) reports the connected power
    # station's battery voltage, and reports it the way the AC200L does:
    # raw 5350 is 53.50 V, not 535.0. Caught in Home Assistant on a hub
    # charging an AC200MAX (bluetti-registers#29), and matching the single
    # register reads from the same hubs earlier the same day (5090, 5199).
    ("m", "Balcotrans", "b_v_total"): {"scale": 0.01},
    ("m", "AC200L", "b_c_total"): {"scale": 0.1},
    ("m", "AC200L", "b_soc_low"): {"writeable": False},
    ("m", "AC200L", "b_soc_high"): {"writeable": False},
    # g_1_i_v (50236), AC240's single-phase grid voltage, read on an AC200PL
    # (IoT 9041.17, #48): whole volts, scale 1 as on AC240. Over 2 hours it
    # tracked a separate voltmeter on the same line (31 readings, which that
    # meter reports only every 2-4 min): 0-6 V lower, median 3 V, with the
    # unit charging at up to 2 kW.
    ("m", "AC200L", "g_1_i_v"): {"scale": 1},
    # EP500P (BLUETTI EP500Pro - the profile carries the device's own type
    # string, as AC200L does): read on two real units by @TobiGitHubi and
    # @BOPOHOP (#35) with the AC500 profile, IoT 9041.17, ARM 4039.07 / DSP
    # 4055.03 on both. AC500's register set and overrides: single-register
    # power totals, 2-part ARM/DSP versions, swapped type string, populated
    # "(Single)" fields, g_i_f 0.01 (49.95 Hz on grid, confirmed on the
    # second unit), b_v_total at AC500's 0.1 (53.4 V). Writes tested by
    # @BOPOHOP on real hardware: ac_o_switch/dc_o_switch switch the outputs
    # (writeable); b_soc_low/b_soc_high read (30/98) but a write is refused
    # with "illegal data address" - read-only, as on AC200L; g_i_switch
    # stops and resumes charging from the grid (writeable).
    # d_inverter_total (50008) is a single signed register here: the
    # inverter's AC-side power - positive while it supplies the AC output
    # (+221 W into a 276 W load), negative while it charges from the grid
    # (-1759 W at 1768 W). DC (PV) input does not show in it: +209 W with
    # 496 W of PV charging the battery and a 275 W AC load.
    # Unconfirmed, carried over from AC500: the energy totals (0.0 on both
    # units), the PV fields (0, no panels seen).
    ("m", "EP500P", "ac_o_p_total"): {"content": "uint16", "length": 1},
    ("m", "EP500P", "pv_i_p_total"): {"content": "uint16", "length": 1},
    ("m", "EP500P", "g_i_p_total"): {"content": "int16", "length": 1},
    ("m", "EP500P", "d_ver_arm"): {"content": "version2"},
    ("m", "EP500P", "d_ver_dsp"): {"content": "version2"},
    ("m", "EP500P", "g_i_f"): {"scale": 0.01},
    ("m", "EP500P", "g_i_p_local"): {"content": "uint16", "length": 1},
    ("m", "EP500P", "ac_o_p_local"): {"content": "uint16", "length": 1},
    ("m", "EP500P", "pv_i_p_local"): {"content": "uint16", "length": 1},
    ("m", "EP500P", "pv_i_e_local"): {"content": "uint16", "length": 1},
    ("m", "EP500P", "d_inverter_type"): {"content": "string_swapped"},
    ("m", "EP500P", "d_inverter_total"): {"content": "int16", "length": 1},
    ("m", "EP500P", "b_soc_low"): {"writeable": False},
    ("m", "EP500P", "b_soc_high"): {"writeable": False},
    ("m", "EP500P", "g_i_c_total_max"): {"writeable": False},

    # FP (BLUETTI FridgePower - the profile carries the device's own type
    # string at 50200, as AC200L and EP500P do; the cloud calls the model
    # "FP" too): read on a real US unit by @MadPB (#38, 2026-09-20), which
    # answered the whole Balco 260 profile and then the whole Balco 500 one
    # (BLUETTI's full BalcoXX set, 50-register blocks, no timeout), values
    # matching the app - energy totals, SOC, thresholds, time to empty to
    # the minute, and the twelve registers the Balco 260 never fills served
    # and several of them populated (local energies and powers). So it is
    # a Balco-family device on the Modbus side, with Balco's register set
    # and decodes: three-part versions, unswapped type string, 0.1 Hz grid
    # frequency, the two-register local fields, b_c's 30000 offset (a
    # magnitude on this unit, both while charging and discharging - the
    # direction is in b_status). Differences seen on that unit: b_v/
    # b_v_total are 0.01 V (raw 2007 = 20.07 V for the 6-cell, 19.2 V
    # pack; 0.1 gave 200.7), and the per-phase grid power is signed
    # (65439 = -97 W importing, matching g_i_p_total -97 W; 64719 = -817 W
    # while charging from the grid). dc_o_switch (57005) is served, unlike
    # the Balco. Writes, tested on a third unit (#38, 2026-09-21): the DC
    # output switch (57005) and the grid charging switch (57009) accept a
    # write and confirm it at the Balco family's internal addresses (2012,
    # 2207); the SOC thresholds refuse one ("illegal data address"), so
    # they stay read-only; the AC output switch (57001, powering the
    # fridge) and the grid feed-in switch (57010) have not been tried.
    # d_charging_mode (57023) is the app's AC charging mode: 0 Standard,
    # 1 Silent, 2 Turbo, each read after the change in the app (a scan of
    # 57000-57299, only 57023 following the app); a write is confirmed at
    # the internal address 2020, as on the Apex 300, the app following and
    # the setting holding (#38).
    ("m", "FP", "b_v"): {"scale": 0.01},
    ("m", "FP", "b_v_total"): {"scale": 0.01},
    ("m", "FP", "g_1_i_p"): {"content": "int"},
    ("m", "FP", "g_2_i_p"): {"content": "int"},
    ("m", "FP", "g_3_i_p"): {"content": "int"},
    ("m", "FP", "ac_o_switch"): {"writeable": False},
    ("m", "FP", "g_o_switch"): {"writeable": False},
    ("m", "FP", "b_soc_low"): {"writeable": False},
    ("m", "FP", "b_soc_high"): {"writeable": False},

    # EP2000 (the EMS box answers as EBOX) - BLUETTI's own EBOX sheet, now read
    # on a real unit with Modbus TCP opened by the app's VPP option (#42):
    # 15 blocks, no error, b_p equal to b_c_total x b_v to the watt. What that
    # first read corrected:
    # - Power that can flow either way is signed. The sheet says so itself for
    #   the per-phase grid power ("int for a device with a power feeding
    #   function") and gives the inverter-port and target blocks as int32. On
    #   the unit they read 65536 - x: the three phases came back as 59011 /
    #   58865 / 61015 W while grid-charging, i.e. -6525 / -6671 / -4521, which
    #   add up to -17717, the very g_i_p_local; the internal-port powers equal
    #   d_inverter_N_p once signed; the active target read -6666.
    # - The versions are two-part, as the unit's web page prints them (V905231,
    #   V503222): 9052.31, 5032.22, not 90.52.31.
    # - The power-limit block's units, per the sheet: seconds for the timeout
    #   and ramp time, percent for the output level (signed, -100..100) and
    #   the ramp rate.
    # - The pack current (51220) is signed, positive while charging: raw 62
    #   charging next to b_c_total 6.3 A, 65518 (-1.8 A) discharging next to
    #   2.0 A. The sheet's "uint" with no offset fits the charging reads only.
    ("m", "EP2000", "b_c"): {"content": "int"},
    # - The pack temperature (51224) is degrees C plus 40, the encoding the
    #   BLUETTI app decodes for every EP2000 temperature and the one the
    #   sheet's -40~160 range describes: 51224 reads 59-63 on packs at room
    #   temperature, the raw range of the app's own pack temperature over
    #   Bluetooth (bluetti-registers#42). Plain C is ruled out by the B700's
    #   61 C cut-off (user manual, ch. 11).
    # - PV3 and PV4 (50276-50283) are left out: the EP2000 has two MPPTs
    #   (PV1+PV2 and PV3+PV4 terminals, Quick Guide), reported as PV1 and PV2
    #   (two different voltages, pv_dc_count 2); the next two slots read 0 V
    #   with 132 W and 2300-2600 A on two units.
    ("m", "EP2000", "b_t_avg"): {"unit": "°C", "offset": -40},
    ("m", "EP2000", "g_1_i_p"): {"content": "int"},
    ("m", "EP2000", "g_2_i_p"): {"content": "int"},
    ("m", "EP2000", "g_3_i_p"): {"content": "int"},
    ("m", "EP2000", "g_1_p_active"): {"content": "int"},
    ("m", "EP2000", "g_2_p_active"): {"content": "int"},
    ("m", "EP2000", "g_3_p_active"): {"content": "int"},
    ("m", "EP2000", "g_1_p_reactive"): {"content": "int"},
    ("m", "EP2000", "g_2_p_reactive"): {"content": "int"},
    ("m", "EP2000", "g_3_p_reactive"): {"content": "int"},
    ("m", "EP2000", "g_1_p_apparent"): {"content": "int"},
    ("m", "EP2000", "g_2_p_apparent"): {"content": "int"},
    ("m", "EP2000", "g_3_p_apparent"): {"content": "int"},
    ("m", "EP2000", "d_inverter_1_p_active_internal"): {"content": "int"},
    ("m", "EP2000", "d_inverter_2_p_active_internal"): {"content": "int"},
    ("m", "EP2000", "d_inverter_3_p_active_internal"): {"content": "int"},
    ("m", "EP2000", "d_p_active_target_l1"): {"content": "int"},
    ("m", "EP2000", "d_p_active_target_l2"): {"content": "int"},
    ("m", "EP2000", "d_p_active_target_l3"): {"content": "int"},
    ("m", "EP2000", "d_p_reactive_target_l1"): {"content": "int"},
    ("m", "EP2000", "d_p_reactive_target_l2"): {"content": "int"},
    ("m", "EP2000", "d_p_reactive_target_l3"): {"content": "int"},
    ("m", "EP2000", "d_p_apparent_target_l1"): {"content": "int"},
    ("m", "EP2000", "d_p_apparent_target_l2"): {"content": "int"},
    ("m", "EP2000", "d_p_apparent_target_l3"): {"content": "int"},
    ("m", "EP2000", "d_iot_ver"): {"content": "version2"},
    ("m", "EP2000", "d_ver_arm"): {"content": "version2"},
    ("m", "EP2000", "d_ver_dsp"): {"content": "version2"},
    ("m", "EP2000", "b_ver_1"): {"content": "version2"},
    ("m", "EP2000", "b_ver_2"): {"content": "version2"},
    ("m", "EP2000", "b_ver_3"): {"content": "version2"},
    ("m", "EP2000", "b_ver_4"): {"content": "version2"},
    ("m", "EP2000", "d_p_limit_timeout"): {"unit": "s"},
    ("m", "EP2000", "d_p_limit_ramp_time"): {"unit": "s"},
    ("m", "EP2000", "d_p_limit_ramp_rate_pct"): {"unit": "%"},
    ("m", "EP2000", "d_p_output_level_pct"): {"content": "int", "unit": "%"},

    # PA030 (BLUETTI Apex 300 - the profile carries the device's own type
    # string at 50200, as AC200L, EP500P and FP do): AC500's register set
    # answered in full on a real unit, 31 isolated block reads without an
    # error, values matching the app (#49). AC500's overrides apply here for
    # the same reason they apply to EP500P - single-register power totals,
    # 2-part ARM/DSP versions, swapped type string, populated "(Single)"
    # fields - with two scales of its own:
    # - b_v_total is 0.01. Raw 5339, then 5312 on the same unit once a 29 W
    #   load came on: 53.39 V sagging to 53.12 V, which is what the manual's
    #   51.2 V / 2,764.8 Wh 16S LFP pack does. At AC500's 0.1 the same two
    #   readings would be a 533 V stack inside a 38 kg box.
    # - b_c_total keeps the generic 0.1, proven by an inequality rather than
    #   carried over: 2.5 A at 53.12 V is 133 W leaving the pack against the
    #   29 W measured at the socket with the DC hub on, while 0.01 would give
    #   13 W - less than the unit was delivering.
    # Unlike its AC500 cousins this model populates the PV metadata (two DC
    # strings declared, both typed DcPv), the energy counters, and the PV2
    # voltage and both PV currents at the Balco 260's addresses (39.2 V on
    # 50274 against 39.3 V in the app; 1.0 A on 50275 for 42 W).
    # g_i_f keeps the generic 0.1, unlike AC500's 0.01: raw 500 on the mains.
    # Both output switches take a write: on real units 57005 went 1 -> 0 -> 1
    # and 57001 0 -> 1 -> 0, read back each time, confirmed at internal
    # addresses 2012 and 2011 as on the Balco family. The grid charging switch
    # (57009) takes a write too, confirmed at 2207: it is the app's "Charge
    # From Grid" setting of the Custom working mode. In Custom, 0 turned the
    # app's slider off and the grid draw went from 1.7 kW to 0, and 1 brought
    # both back; in Backup the unit kept charging from the grid at 0. On the
    # AC family the SOC thresholds refuse a write outright, and so they do
    # here: "illegal data address" on 57016 and 57017 (#49).
    # The PV and grid-charging energy totals (50014, 50016) are served, at the
    # Balco 260's addresses: 788.1 and 480.4 kWh on that unit.
    ("m", "PA030", "ac_o_p_total"): {"content": "uint16", "length": 1},
    ("m", "PA030", "pv_i_p_total"): {"content": "uint16", "length": 1},
    ("m", "PA030", "g_i_p_total"): {"content": "int16", "length": 1},
    ("m", "PA030", "d_ver_arm"): {"content": "version2"},
    ("m", "PA030", "d_ver_dsp"): {"content": "version2"},
    ("m", "PA030", "g_i_p_local"): {"content": "uint16", "length": 1},
    ("m", "PA030", "ac_o_p_local"): {"content": "uint16", "length": 1},
    ("m", "PA030", "pv_i_p_local"): {"content": "uint16", "length": 1},
    ("m", "PA030", "pv_i_e_local"): {"content": "uint16", "length": 1},
    ("m", "PA030", "d_inverter_type"): {"content": "string_swapped"},
    ("m", "PA030", "b_v_total"): {"scale": 0.01},
    ("m", "PA030", "b_soc_low"): {"writeable": False},
    ("m", "PA030", "b_soc_high"): {"writeable": False},
    # d_charging_mode (57023): the app's charging mode - 0 Standard, 1 Silent,
    # 2 Turbo, as on the AC200PL, plus 4 Custom; each value read after a
    # change in the app and written back, the app following (#49). The app
    # sets it only while the unit's physical selector is on Auto.
    ("m", "PA030", "d_charging_mode"): {"options": "apex_charging_mode"},
    # A unit on the grid with a B500K attached (bluetti-registers#49): the
    # totals cover the unit and the B500K (18 % against 11 % and 22 % in the
    # app, weighted by capacity), and the pack block at 51200 is the unit's
    # own battery - type "AP300", the unit's serial, its BMS version v1073.08
    # as the app prints it. The pack's voltage and current (51219/51220) read
    # 0 and are left out, as is 51008, a copy of 51007. The inverter and grid
    # phase powers are single registers (the next one holds the voltage):
    # 50008 read -585 W and 50256 -582 W while the grid supplied 585 W.
    # A split-phase (120/240 V) unit reports its second leg: with a load on
    # both, the AC output read 455 W / 122.7 V / 4.4 A on L1 and 122 W /
    # 120.8 V / 1.2 A on L2 (50244 = 2 phases), summing to the 577 W total,
    # and the inverter's L2 status, voltage and current (121.2 V, 1.2 A). Its
    # L2 power read 0 under that load and the grid's L2 (50238-50240) 0 while
    # L1 drew 997 W, so both stay out.
    ("m", "PA030", "d_inverter_total"): {"content": "int16", "length": 1},
    ("m", "PA030", "g_1_i_p"): {"content": "int16", "length": 1},
    ("m", "PA030", "d_inverter_1_p"): {"content": "int16", "length": 1},
    ("m", "PA030", "b_ver_1"): {"content": "version2"},
    # The IoT version spans 53011-53012 (low word first) and is only served
    # as one two-register read; 53012 alone is refused. 802614 = 8026.14.
    ("m", "PA030", "d_iot_ver"): {"content": "version2"},

    # AC240 (single phase, one PV input, no feed-in): full 0-65535 single-
    # register scan of a real unit with the AC500 profile (@masieri,
    # 2026-10-07..10), IoT 9041.17, ARM 2094.02, DSP 2095.04, BMS 1035.04 as
    # shown in the app. Only 50002-57026 answer. AC500's encodings apply:
    # single-register power totals and "(Single)" fields, 2-part versions,
    # swapped type string - the IoT block (53001-53011) is swapped and
    # 2-part too (53011 "cbb5 000d" = 9041.17). Differences, measured:
    # - The grid and AC output powers (50006 = 50215 = 50235, 50217 =
    #   50245) are apparent power: with a cos(phi) < 1 load they read above
    #   the real power, so VA. 50008 = 50256 is the inverter's real power,
    #   signed (negative while charging), and 50009 does not answer.
    # - Voltages are whole volts: 50236 / 50257 raw 236 / 235 on a 230 V
    #   grid, not 23.6 V. The pack voltage 51219 is 0.01 V (5290 = 52.9 V,
    #   next to b_v_total 53.2 V at 0.1).
    # - g_i_f keeps the generic 0.1 (raw 500). g_i_switch accepts a write
    #   and grid charging follows; the SOC thresholds refuse one.
    #   The g_i_switch is writable only if "charging mode" is set to "custom UPS";
    #   Nowadays you can only set the charging mode by app
    #   I didn't discover the register that shows the carging mode yet
    #   further investigation about this on next commit
    ("m", "AC240", "ac_o_p_total"): {"content": "uint16", "length": 1},
    ("m", "AC240", "pv_i_p_total"): {"content": "uint16", "length": 1},
    ("m", "AC240", "g_i_p_total"): {"content": "int16", "length": 1, "unit": "VA", "device_class": "apparent_power"},
    ("m", "AC240", "d_inverter_total"): {"content": "int16", "length": 1},
    ("m", "AC240", "d_ver_arm"): {"content": "version2"},
    ("m", "AC240", "d_ver_dsp"): {"content": "version2"},
    ("m", "AC240", "d_iot_ver"): {"content": "version2"},
    ("m", "AC240", "b_ver_1"): {"content": "version2"},
    ("m", "AC240", "d_inverter_type"): {"content": "string_swapped"},
    ("m", "AC240", "d_iot_model"): {"content": "string_swapped"},
    ("m", "AC240", "g_i_p_local"): {"content": "uint16", "length": 1, "unit": "VA", "device_class": "apparent_power"},
    ("m", "AC240", "ac_o_p_local"): {"content": "uint16", "length": 1, "unit": "VA", "device_class": "apparent_power"},
    ("m", "AC240", "pv_i_p_local"): {"content": "uint16", "length": 1},
    ("m", "AC240", "pv_i_e_local"): {"content": "uint16", "length": 1},
    ("m", "AC240", "g_1_i_p"): {"unit": "VA", "device_class": "apparent_power"},
    ("m", "AC240", "ac_1_o_p"): {"unit": "VA", "device_class": "apparent_power"},
    ("m", "AC240", "g_1_i_v"): {"scale": 1},
    ("m", "AC240", "ac_1_o_v"): {"scale": 1},
    ("m", "AC240", "b_v"): {"scale": 0.01},
    ("m", "AC240", "b_soc_low"): {"writeable": False},
    ("m", "AC240", "b_soc_high"): {"writeable": False},
    # AC300: reads with AC500's register set and encodings on a real unit
    # (bluetti-community/bluetti-registers#47), 50200 reporting "AC300".
    # Compared with the BLUETTI app at the same moment: PV and AC output
    # power, PV yield, SoC, both output switches, the SOC limits, and the
    # ARM, DSP and IoT versions (53011-53012, 2-part as on AC240).
    # Left out because they carry nothing here: the per-input PV fields and
    # counts (0 / Reserve with solar coming in) and ac_o_e_total (0.0 kWh).
    # pv_1_i_p is at 50219 here, AC500's pv_i_p_local: it reads the app's
    # DC Input Power 1, also checked on the device display. Nothing found
    # carries the second input.
    # Left out as not compared with anything yet: g_o_e_total, and the IoT
    # model and serial (53001 reads "AC300" again).
    # Writes: ac_o_switch and dc_o_switch are accepted and the outputs
    # follow, the AC output seen going off and back on at the device; the
    # SOC limits refuse a write.
    # g_i_switch (57009) is left out: it reads 1 with Grid Charge off as
    # with it on, and a write to it changes nothing in the app.
    ("m", "AC300", "ac_o_p_total"): {"content": "uint16", "length": 1},
    ("m", "AC300", "pv_i_p_total"): {"content": "uint16", "length": 1},
    ("m", "AC300", "g_i_p_total"): {"content": "int16", "length": 1},
    ("m", "AC300", "d_ver_arm"): {"content": "version2"},
    ("m", "AC300", "d_ver_dsp"): {"content": "version2"},
    ("m", "AC300", "d_iot_ver"): {"content": "version2"},
    ("m", "AC300", "g_i_f"): {"scale": 0.01},
    ("m", "AC300", "g_i_p_local"): {"content": "uint16", "length": 1},
    ("m", "AC300", "ac_o_p_local"): {"content": "uint16", "length": 1},
    ("m", "AC300", "pv_i_e_local"): {"content": "uint16", "length": 1},
    ("m", "AC300", "d_inverter_type"): {"content": "string_swapped"},
    ("m", "AC300", "b_soc_low"): {"writeable": False},
    ("m", "AC300", "b_soc_high"): {"writeable": False},
    # 5-100 in the BLUETTI app (the Balco series' one SoC slider covers both
    # limits).
    ("m", "Balco260", "b_soc_low"): {"num_min": 5},
    ("m", "Balco260", "b_soc_high"): {"num_min": 5},
    ("m", "EP2000", "b_soc_low"): {"num_min": 5},
    ("m", "EP2000", "b_soc_high"): {"num_min": 5},
    ("m", "Balco500", "b_soc_low"): {"num_min": 5},
    ("m", "Balco500", "b_soc_high"): {"num_min": 5},
    # d_working_mode (57020) takes a write on a Balco 260 and a Balco 500:
    # Custom, Self-Consumption and Backup each written and read back on a
    # real unit of each model, the app following. The BLUETTI app offers a
    # Balco these three modes - 1, 2 and 4 - and no Time of Use.
    ("m", "Balco260", "d_working_mode"): {
        "writeable": True,
        "options": "balco_working_mode",
    },
    ("m", "Balco500", "d_working_mode"): {
        "writeable": True,
        "options": "balco_working_mode",
    },
    # The FridgePower's 57020 is the app's UPS mode: 1 Customized UPS, 2 PV
    # Priority UPS, 4 Standard UPS, 5 Time Control UPS, each read after the
    # change in the app. A same-value write is refused (illegal data
    # address), so read-only. Power lifting (57022) and AC ECO (57024) each
    # take a write, confirmed at the internal addresses 2021 and 2017, the
    # app following (#38).
    ("m", "FP", "d_working_mode"): {
        "writeable": False,
        "options": "ups_working_mode",
    },
}


def create_special_fields(n: str, field: dict[str, Any], com: str, device: str):
    if n in AMOUNT_FIELDS:
        field["content"] = "uint"
        field["category"] = "diagnostic"

    if n in BATTERY_SOC:
        field["content"] = "uint"
        field["unit"] = "%"
        field["num_min"] = 0
        field["num_max"] = 100
        field["state_class"] = "measurement"
        field["device_class"] = "battery"

    if n in BATTERY_SOH:
        field["content"] = "uint"
        field["unit"] = "%"
        field["num_min"] = 0
        field["num_max"] = 100
        field["category"] = "diagnostic"
        field["state_class"] = "measurement"

    if n in ENUM_FIELDS:
        field["content"] = "enum"
        field["category"] = "diagnostic"

    if n in PACK_TIME_FIELDS:
        field["content"] = "uint"
        field["unit"] = "min"
        field["category"] = "diagnostic"

    if n in PHASE_COUNT_FIELDS:
        field["content"] = "uint"
        field["category"] = "diagnostic"

    if n in UNDECODED_BITMAP_FIELDS or n in UNDECODED_STATUS_FIELDS:
        field["content"] = "uint"
        field["category"] = "diagnostic"
        # A few of these names contain "_mode_" (d_operational_mode_status,
        # d_storage_mode_status, d_local_control_mode_status), which the generic
        # suffix inference above treats as a writeable, named-options enum - not
        # right for a status register this schema leaves undecoded. Clear it back
        # out.
        field.pop("options", None)
        field.pop("writeable", None)

    if n in EP2000_DIAGNOSTIC_FIELDS:
        field["content"] = "int"
        field["category"] = "diagnostic"
        # Static ratings, not live telemetry - no state_class/device_class even
        # where the name happens to match a live sensor's suffix convention. Most
        # of this block has no unit in the official sheet either (only
        # d_rated_v/d_rated_f do - see their own cases below), so drop any unit
        # a suffix match may have guessed rather than assert one that isn't
        # actually confirmed.
        field.pop("state_class", None)
        field.pop("device_class", None)
        field.pop("unit", None)

    match (n):
        case "g_i_p_total" | "d_inverter_total" | "g_i_p_local":
            # Signed ("int"), not the generic "_p" suffix rule's own
            # unsigned default - confirmed by the official Cassandra
            # register list (see MULTI_REGISTER_FIELD_LENGTHS's own comment
            # above): "Grid Power (Total)" (50006) and "Inverter Power
            # (Total)" (50008) are both documented "int"; "Grid Charging
            # Power (Single)" (50215, g_i_p_local) likewise. Real-world
            # evidence: a live Balco260 diagnostics dump showed
            # d_inverter_total decode to 64923 - impossible for this
            # device class - while charging; reinterpreted as signed
            # 32-bit, the sign flips to a small, physically sane negative
            # value (a "power flowing into the battery" convention).
            field["content"] = "int"
            field["unit"] = "W"
            field["state_class"] = "measurement"
            field["device_class"] = "power"
        case "g_1_i_c" | "g_2_i_c" | "g_3_i_c":
            # Signed ("int"), unlike the generic "_c" suffix rule's own
            # unsigned default - confirmed by the official Cassandra
            # register list: "Grid1/2/3 Current" (50237/50240/50243) are
            # each documented "int", unlike the AC Load/PV current fields
            # nearby (all "uint"). Single register each, unlike the "int"
            # fields above - no width fix needed here, only the sign.
            field["content"] = "int"
            field["unit"] = "A"
            field["scale"] = 0.1
            field["state_class"] = "measurement"
            field["device_class"] = "current"
        case "g_i_c_total_max":
            field["content"] = "int"
            field["unit"] = "A"
            field["scale"] = 1
            field["device_class"] = "current"
            field["num_min"] = 1
            field["num_max"] = 16
            # Grig input current max = 16A in 220/230/240V version of EP500Pro
            field["writeable"] = True
            field["category"] = "config"
        case "d_inverter_1_p" | "d_inverter_2_p" | "d_inverter_3_p":
            # Signed ("int"), contradicting the official Cassandra register
            # list's own "uint" for these specific fields (50256/50260/
            # 50264, "Inverter1/2/3 Power") - real-world evidence overrides
            # the spec here, same as AC500's d_serial earlier. A live
            # Balco260 diagnostics dump (single active inverter,
            # d_num_inverters=1) showed d_inverter_1_p decode to 64325
            # while d_inverter_total (50008, already confirmed signed and
            # fixed - see the case above) read -1211 at the same instant.
            # With exactly one inverter active, the total must equal that
            # one inverter's own value - true only if d_inverter_1_p is
            # also signed: 64325 reinterpreted as a 16-bit signed value is
            # -1211, an exact match, not an approximation.
            field["content"] = "int"
            field["unit"] = "W"
            field["state_class"] = "measurement"
            field["device_class"] = "power"
        case "d_inverter_status":
            field["options"] = "inverter_status"
        case "d_inverter_warning":
            field["options"] = "inverter_warning"
        case "d_inverter_fault":
            field["options"] = "inverter_fault"
        case "d_inverter_type":
            field["content"] = "string"
            field["length"] = 6
            field["category"] = "diagnostic"
        case "b_type":
            field["content"] = "string"
            field["length"] = 6
            field["category"] = "diagnostic"
        case "b_cycle_count":
            field["state_class"] = "measurement"
        case "b_soc_low":
            field["content"] = "uint"
            field["unit"] = "%"
            field["num_min"] = 0
            field["num_max"] = 100
            field["writeable"] = True
            field["category"] = "config"
        case "b_soc_high":
            field["content"] = "uint"
            field["unit"] = "%"
            field["num_min"] = 0
            field["num_max"] = 100
            field["writeable"] = True
            field["category"] = "config"
        case "d_time_remaining":
            field["content"] = "uint"
            field["unit"] = "h"
            field["scale"] = 0.1
        case "d_power_off":
            field["content"] = "bool"
            field["writeable"] = True
        case "dc_eco_mode":
            field["options"] = "eco_mode"
        case "ac_eco_mode":
            field["options"] = "eco_mode"
        case "d_charging_mode":
            field["options"] = "charging_mode"
        case "ac_o_mode":
            field["options"] = "output_mode"
        case "ac_ups_mode":
            field["options"] = "ups_mode"
        case "d_display_mode":
            field["options"] = "display_mode"
        case "d_working_mode":
            # The app's working mode: 1 Custom, 2 Self-Consumption, 4 Backup,
            # 5 Time of Use, each read after a change in the app (Apex 300;
            # Custom, Self-Consumption and Backup on a Balco 260 and a Balco
            # 500). A same-value write is refused on the Apex 300 (illegal
            # data address), so read-only there; both Balco models take the
            # write (their overrides).
            field["options"] = "working_mode"
            field["writeable"] = False
        case "g_i_c_max":
            # The app's Max. Grid Charging Current, in whole amps: 10, 7 and
            # 4 read after the same three settings in the app. A setting,
            # not a measurement, and not write-tested.
            field["content"] = "uint"
            field["unit"] = "A"
            field.pop("scale", None)
            field.pop("state_class", None)
            field["category"] = "config"
        case "d_split_phase_mode":
            field["options"] = "split_phase_mode"
        case "d_led_mode":
            field["options"] = "led_mode"
        case "d_inverter_1_status" | "d_inverter_2_status" | "d_inverter_3_status":
            # Same options table as d_inverter_status (50022) - its [0..7] value
            # set is a superset of this per-inverter field's own [0..5] range.
            field["options"] = "inverter_status"
        case "b_status":
            field["content"] = "enum"
            field["options"] = "pack_charging_status"
            field["category"] = "diagnostic"
        case "pv_1_i_type" | "pv_2_i_type" | "pv_3_i_type" | "pv_4_i_type":
            # Reintroducing this after commit 8f5dadd reverted the same idea:
            # that attempt's PvType enum only covered 0-3 (reserve/car/
            # adapter/other) and never mapped 100/101 (DC PV/AC PV, "only
            # available on some models" per the official sheet's remark
            # column) - and every real Balco260 reports 100, so every real
            # read hit modbus_connection's "no mapping" fallback. This isn't
            # a d_ems_ctrl-style unmodeled control register (see that case
            # above) - it's exactly 6 well-defined values, just non-
            # sequential ones. bluetti-modbus-lib's hand-written PvType enum
            # class (unlike this schema's own positional enum arrays, which
            # can't cleanly represent a jump to 100) has no trouble encoding
            # arbitrary int values, so this time all 6 are covered.
            field["content"] = "enum"
            field["options"] = "pv_type"
            field["category"] = "diagnostic"
        case "pv_dc_count" | "pv_ac_count":
            # Both pack into the same register (50267, "PV connection
            # quantity per inverter") - bit0-3: number of DC PV strings,
            # bit4-7: number of AC PV strings (the official sheet's own
            # remark column) - the same "documented bits inside a register"
            # situation bit_flag() already handles for d_status on S Meter,
            # just two 4-bit counts instead of one bit. Was one undecoded
            # "pv_count" uint (UNDECODED_BITMAP_FIELDS above); split into
            # these two named fields at the same address instead. The actual
            # nibble extraction is bluetti-modbus-lib's job (import.py), not
            # this schema's - it only needs the field to exist and read as a
            # plain uint, same as every other special-decode field here
            # (b_c, d_status).
            field["content"] = "uint"
            field["category"] = "diagnostic"
        case "d_self_consumption":
            field["content"] = "uint"
            field["unit"] = "%"
            field["num_min"] = 0
            field["num_max"] = 100
            field["state_class"] = "measurement"
        case "d_iot_model":
            field["content"] = "string"
            field["length"] = 6
            field["category"] = "diagnostic"
        case "d_manufacturer":
            field["content"] = "string"
            field["length"] = 16
            field["category"] = "diagnostic"
        case "d_rated_v":
            field["content"] = "uint"
            field["unit"] = "V"
            field["category"] = "diagnostic"
        case "d_rated_f":
            field["content"] = "uint"
            field["unit"] = "Hz"
            field["scale"] = 0.01
            field["category"] = "diagnostic"
        case "d_ems_ctrl" | "d_battery_control" | "d_ramp_rate":
            # Control-mode registers with sparse/non-positional value sets (see
            # the official sheet's own remarks) - not modeled as a named enum.
            field["content"] = "uint"
            field["writeable"] = True
            field["category"] = "config"
        case "d_export_limit" | "d_storage_set_point" | "d_op_mod_gen_lim_w" | "d_op_mod_load_lim_w":
            field["content"] = "uint"
            field["unit"] = "W"
            field["writeable"] = True
            field["category"] = "config"
        case "d_hw_ver":
            # ASCII per the official sheet ("HwVer:5.0"), unlike every other
            # _ver field in this schema (which are numeric) - overrides the
            # generic _ver suffix inference below.
            field["content"] = "string"
            field["length"] = 2
            field["category"] = "diagnostic"

    if (com, device, n) in DEVICE_FIELD_OVERRIDES:
        field.update(DEVICE_FIELD_OVERRIDES[(com, device, n)])

    # Bluetooth register
    if com == "b":
        return field

    # Modbus-TCP register

    # voltage need scaling 0.1 on modbus-tcp - except d_rated_v, whose official
    # unit is a plain "1V" (no scaling), unlike every other _v field in this
    # schema.
    if ("_v_" in n or n.endswith("_v")) and n != "d_rated_v":
        field["scale"] = 0.1

    # enums need length on modbus-tcp
    if n == "d_inverter_warning":
        field["length"] = 4
    if n == "d_inverter_fault":
        field["length"] = 5

    if n in MULTI_REGISTER_FIELD_LENGTHS:
        field["length"] = MULTI_REGISTER_FIELD_LENGTHS[n]

    # b_i_e on modbus-tcp is Wh and needs no scale
    # b_o_e on modbus-tcp is Wh and needs no scale
    if n in ["b_i_e", "b_o_e"]:
        del field["scale"]
        field["unit"] = "Wh"

    # Re-applied here, after MULTI_REGISTER_FIELD_LENGTHS above - that check
    # is purely name-keyed (no device awareness) and runs unconditionally,
    # so it would otherwise silently overwrite an override's own "length"
    # (see e.g. the AC500 g_i_p_local/etc. entries above, which need
    # length=1 to stick, not the 2 Balco260/EP2000 are confirmed to need).
    if (com, device, n) in DEVICE_FIELD_OVERRIDES:
        field.update(DEVICE_FIELD_OVERRIDES[(com, device, n)])
        # An override can take writability away from a field the generic
        # rules make writeable (AC200L's b_soc_low/b_soc_high); the schema
        # only knows the key as "set to true", so drop it rather than emit
        # false.
        if field.get("writeable") is False:
            del field["writeable"]

    return field
