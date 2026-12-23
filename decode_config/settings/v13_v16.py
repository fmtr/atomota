"""Tasmota settings definitions v13 to v16."""

import copy
from decode_config.constants import INTERNAL, SETTINGVAR, VIRTUAL
from decode_config.hardware import HARDWARE
from decode_config.helpers import float32read
from decode_config.settings.v10_v12 import SETTING_12_5_0_3
# ======================================================================
SETTING_13_0_0_1 = copy.deepcopy(SETTING_12_5_0_3)
SETTING_13_0_0_1.update             ({
    'zcdimmerset':                  (HARDWARE.ESP,   '<H',  0xEA6,       ([5],  None,                           ('Light',       '"ZCDimmerSet{} {}".format(#+1,$/100)')) ),
                                    })
SETTING_13_0_0_1['flag6'][1].update ({
        'zcfallingedge':            (HARDWARE.ESP,   '<L', (0xF74,1, 9), (None, None,                           ('SetOption',   '"SO155 {}".format($)')) ),
                                    })
# ======================================================================
SETTING_13_0_0_2 = copy.deepcopy(SETTING_13_0_0_1)
SETTING_13_0_0_2.update             ({
    'battery_level_percent':        (HARDWARE.ESP,   'B',   0x73A,       (None, '0 <= $ <= 101',                ('Zigbee',      '"BatteryPercentage {}".format($)')) ),
    # Tasmota driver setting files (filesystem), appended to the config data
    # xdrv_03_esp32_energy.ino tEnergySettings (XDRV_03_VERSION 0x0102), file /.drvset003 appended to the config data
    '/.drvset003':              (HARDWARE.ESP32, {
        'crc32':                    (HARDWARE.ESP32, '<L',  0x000, (None, None, (VIRTUAL, None)), (False, False)),
        'version':                  (HARDWARE.ESP32, '<H',  0x004, (None, None, (VIRTUAL, None))),
        'energy_kWhdoy':            (HARDWARE.ESP32, '<H',  0x006, (None, None, (VIRTUAL, None))),
        'energy_kWhtotal_time':     (HARDWARE.ESP32, '<L',  0x008, (None, None, (VIRTUAL, None))),
        'flag':                     (HARDWARE.ESP32, '<H',  0x00C, (None, None, (VIRTUAL, None))),
        'gui_display':              (HARDWARE.ESP32, 'B',   0x00E, (None, None, (VIRTUAL, None))),
        'gui_cols':                 (HARDWARE.ESP32, 'B',   0x00F, (None, None, (VIRTUAL, None))),
        'spare32_1':                (HARDWARE.ESP32, '<L',  0x010, (None, None, (VIRTUAL, None))),
        'spare32_2':                (HARDWARE.ESP32, '<L',  0x014, (None, None, (VIRTUAL, None))),
        'spare32_3':                (HARDWARE.ESP32, '<L',  0x018, (None, None, (VIRTUAL, None))),
        'spare32_4':                (HARDWARE.ESP32, '<L',  0x01C, (None, None, (VIRTUAL, None))),
        'power_calibration':        (HARDWARE.ESP32, '<L',  0x020, ([8], None, (VIRTUAL, None))),
        'voltage_calibration':      (HARDWARE.ESP32, '<L',  0x040, ([8], None, (VIRTUAL, None))),
        'current_calibration':      (HARDWARE.ESP32, '<L',  0x060, ([8], None, (VIRTUAL, None))),
        'frequency_calibration':    (HARDWARE.ESP32, '<L',  0x080, ([8], None, (VIRTUAL, None))),
        'energy_today_kWh':         (HARDWARE.ESP32, '<f',  0x0A0, ([8], None, (VIRTUAL, None)), float32read),
        'energy_yesterday_kWh':     (HARDWARE.ESP32, '<f',  0x0C0, ([8], None, (VIRTUAL, None)), float32read),
        'energy_total_kWh':         (HARDWARE.ESP32, '<f',  0x0E0, ([8], None, (VIRTUAL, None)), float32read),
        'energy_export_kWh':        (HARDWARE.ESP32, '<f',  0x100, ([8], None, (VIRTUAL, None)), float32read),
        'power_delta':              (HARDWARE.ESP32, '<H',  0x120, ([8], None, (VIRTUAL, None))),
        'tariff':                   (HARDWARE.ESP32, '<H',  0x130, ([4, 2], None, (VIRTUAL, None))),
        'energy_usage':             (HARDWARE.ESP32, {
            'usage_total_kWh':          (HARDWARE.ESP32, '<f',  0x140, ([4], None, (VIRTUAL, None)), float32read),
            'return_total_kWh':         (HARDWARE.ESP32, '<f',  0x150, ([4], None, (VIRTUAL, None)), float32read),
            'last_return_total_kWh':    (HARDWARE.ESP32, '<f',  0x160, (None, None, (VIRTUAL, None)), float32read),
            'last_usage_total_kWh':     (HARDWARE.ESP32, '<f',  0x164, (None, None, (VIRTUAL, None)), float32read),
                                    }, 0x140, (None, None, (VIRTUAL, None)), (None, None) ),
                                },  0x000, (None, None, (VIRTUAL, None)), (None, None) ),
    # xdrv_27_esp32_shutter.ino SHUTTERSETTINGS (SHUTTER_VERSION 0x0101), file /.drvset027 appended to the config data
    '/.drvset027':              (HARDWARE.ESP32, {
        'crc32':                    (HARDWARE.ESP32, '<L',  0x000, (None, None, (VIRTUAL, None)), (False, False)),
        'version':                  (HARDWARE.ESP32, '<H',  0x004, (None, None, (VIRTUAL, None))),
        'spare':                    (HARDWARE.ESP32, '<H',  0x006, (None, None, (VIRTUAL, None))),
        'shutter_accuracy':         (HARDWARE.ESP32, 'B',   0x008, (None, None, (VIRTUAL, None))),
        'shutter_mode':             (HARDWARE.ESP32, 'B',   0x009, (None, None, (VIRTUAL, None))),
        'shutter_motorstop':        (HARDWARE.ESP32, '<H',  0x00A, (None, None, (VIRTUAL, None))),
        'open_velocity_max':        (HARDWARE.ESP32, '<H',  0x00C, (None, None, (VIRTUAL, None))),
        'shutter_tilt_config':      (HARDWARE.ESP32, 'b',   0x00E, ([5, 16], None, (VIRTUAL, None))),
        'shutter_tilt_pos':         (HARDWARE.ESP32, 'b',   0x05E, ([16], None, (VIRTUAL, None))),
        'shutter_opentime':         (HARDWARE.ESP32, '<H',  0x06E, ([16], None, (VIRTUAL, None))),
        'shutter_closetime':        (HARDWARE.ESP32, '<H',  0x08E, ([16], None, (VIRTUAL, None))),
        'shuttercoeff':             (HARDWARE.ESP32, '<h',  0x0AE, ([5, 16], None, (VIRTUAL, None))),
        'shutter_options':          (HARDWARE.ESP32, 'B',   0x14E, ([16], None, (VIRTUAL, None))),
        'shutter_set50percent':     (HARDWARE.ESP32, 'B',   0x15E, ([16], None, (VIRTUAL, None))),
        'shutter_position':         (HARDWARE.ESP32, 'B',   0x16E, ([16], None, (VIRTUAL, None))),
        'shutter_startrelay':       (HARDWARE.ESP32, 'B',   0x17E, ([16], None, (VIRTUAL, None))),
        'shutter_motordelay':       (HARDWARE.ESP32, 'B',   0x18E, ([16], None, (VIRTUAL, None))),
        'shutter_pwmrange':         (HARDWARE.ESP32, '<H',  0x19E, ([2, 16], None, (VIRTUAL, None))),
        'shutter_button_old':       (HARDWARE.ESP32, {
            'enabled':                  (HARDWARE.ESP32, 'B',   0x1DE, (None, None, (VIRTUAL, None))),
            'mqtt_all':                 (HARDWARE.ESP32, 'B',   0x1DF, (None, None, (VIRTUAL, None))),
            'shutter_number':           (HARDWARE.ESP32, 'B',   0x1E0, (None, None, (VIRTUAL, None))),
            'position':                 (HARDWARE.ESP32, {
                'pos':                      (HARDWARE.ESP32, 'b',   0x1E1, (None, None, (VIRTUAL, None))),
                'tilt':                     (HARDWARE.ESP32, 'b',   0x1E2, (None, None, (VIRTUAL, None))),
                'mqtt_broadcast':           (HARDWARE.ESP32, 'B',   0x1E3, (None, None, (VIRTUAL, None))),
                                        }, 0x1E1, ([4], None, (VIRTUAL, None)), (None, None) ),
                                    }, 0x1DE, ([32], None, (VIRTUAL, None)), (None, None) ),
        'shutter_button':           (HARDWARE.ESP32, {
            'enabled':                  (HARDWARE.ESP32, 'B',   0x3BE, (None, None, (VIRTUAL, None))),
            'mqtt_all':                 (HARDWARE.ESP32, 'B',   0x3BF, (None, None, (VIRTUAL, None))),
            'shutter_number':           (HARDWARE.ESP32, 'B',   0x3C0, (None, None, (VIRTUAL, None))),
            'position':                 (HARDWARE.ESP32, {
                'pos':                      (HARDWARE.ESP32, 'b',   0x3C1, (None, None, (VIRTUAL, None))),
                'tilt':                     (HARDWARE.ESP32, 'b',   0x3C2, (None, None, (VIRTUAL, None))),
                'mqtt_broadcast':           (HARDWARE.ESP32, 'B',   0x3C3, (None, None, (VIRTUAL, None))),
                'pos_incrdecr':             (HARDWARE.ESP32, 'b',   0x3C4, (None, None, (VIRTUAL, None))),
                'tilt_incrdecr':            (HARDWARE.ESP32, 'b',   0x3C5, (None, None, (VIRTUAL, None))),
                                        }, 0x3C1, ([4], None, (VIRTUAL, None)), (None, None) ),
                                    }, 0x3BE, ([32], None, (VIRTUAL, None)), (None, None) ),
                                },  0x000, (None, None, (VIRTUAL, None)), (None, None) ),
    # xdrv_86_esp32_sonoff_spm.ino tSspmSettings (XDRV_86_VERSION 0x0104), file /.drvset086 appended to the config data
    '/.drvset086':              (HARDWARE.ESP32, {
        'crc32':                    (HARDWARE.ESP32, '<L',  0x000, (None, None, (VIRTUAL, None)), (False, False)),
        'version':                  (HARDWARE.ESP32, '<H',  0x004, (None, None, (VIRTUAL, None))),
        'flag':                     (HARDWARE.ESP32, {
            'dump':                 (HARDWARE.ESP32, '<H', (0x006,1,0), (None, None, (VIRTUAL, None))),
            'display':              (HARDWARE.ESP32, '<H', (0x006,2,1), (None, None, (VIRTUAL, None))),
                                    }, 0x006, (None, None, (VIRTUAL, None)), (None, None) ),
        'module_map':               (HARDWARE.ESP32, '<H',  0x008, ([32], None, (VIRTUAL, None))),
        'energy_total':             (HARDWARE.ESP32, '<f',  0x048, ([32, 4], None, (VIRTUAL, None)), float32read),
        'energy_yesterday':         (HARDWARE.ESP32, '<f',  0x248, ([32, 4], None, (VIRTUAL, None)), float32read),
        'simulate_count':           (HARDWARE.ESP32, '<L',  0x448, (None, None, (VIRTUAL, None))),
                                },  0x000, (None, None, (VIRTUAL, None)), (None, None) ),
    # xdrv_87_esp32_sonoff_tm1621.ino tXdrv87Settings (XDRV_87_VERSION 0x0104), file /.drvset087 appended to the config data
    '/.drvset087':              (HARDWARE.ESP32, {
        'crc32':                    (HARDWARE.ESP32, '<L',  0x000, (None, None, (VIRTUAL, None)), (False, False)),
        'version':                  (HARDWARE.ESP32, '<H',  0x004, (None, None, (VIRTUAL, None))),
        'rotate':                   (HARDWARE.ESP32, 'B',   0x006, (None, None, (VIRTUAL, None))),
        'spare':                    (HARDWARE.ESP32, 'B',   0x007, (None, None, (VIRTUAL, None))),
        'line':                     (HARDWARE.ESP32, 'B',   0x008, ([2, 8], None, (VIRTUAL, None))),
        'unit':                     (HARDWARE.ESP32, 'B',   0x018, ([2, 8], None, (VIRTUAL, None))),
                                },  0x000, (None, None, (VIRTUAL, None)), (None, None) ),
                                    })
# ======================================================================
SETTING_13_1_0_1 = copy.deepcopy(SETTING_13_0_0_2)
SETTING_13_1_0_1.update             ({
    'my_gp_esp32c2':                (HARDWARE.ESP32C2,
                                                     '<H',  0x3AC,       ([21], None,                           ('Management',  '"Gpio{} {}".format(#, $)')) ),
    'my_gp_esp32c6':                (HARDWARE.ESP32C6,
                                                     '<H',  0x3AC,       ([31], None,                           ('Management',  '"Gpio{} {}".format(#, $)')) ),
                                    })
SETTING_13_1_0_1['user_template_esp32'][1].update({
        'base_esp32c2':             (HARDWARE.ESP32C2,
                                                     'B',   0x71F,       (None, None,                           ('Management',  '"Template {{\\\"NAME\\\":\\\"{}\\\",\\\"GPIO\\\":{},\\\"FLAG\\\":{},\\\"BASE\\\":{}}}".format(@["templatename"],@["user_template_esp32"]["gpio_esp32c2"],@["user_template_esp32"]["flag_esp32c2"],$)')), ('$+1','$-1') ),
        'gpio_esp32c2':             (HARDWARE.ESP32C2,
                                                     '<H',  0x3FC,       ([21], None,                           ('Management',  None)), ('1 if $==65504 else $','65504 if $==1 else $')),
        'flag_esp32c2':             (HARDWARE.ESP32C2,
                                                     '<H',  0x3FC+(2*21),(None, None,                           ('Management',  None)) ),
        'base_esp32c6':             (HARDWARE.ESP32C6,
                                                     'B',   0x71F,       (None, None,                           ('Management',  '"Template {{\\\"NAME\\\":\\\"{}\\\",\\\"GPIO\\\":{},\\\"FLAG\\\":{},\\\"BASE\\\":{}}}".format(@["templatename"],@["user_template_esp32"]["gpio_esp32c6"],@["user_template_esp32"]["flag_esp32c6"],$)')), ('$+1','$-1') ),
        'gpio_esp32c6':             (HARDWARE.ESP32C6,
                                                     '<H',  0x3FC,       ([31], None,                           ('Management',  None)), ('1 if $==65504 else $','65504 if $==1 else $')),
        'flag_esp32c6':             (HARDWARE.ESP32C6,
                                                     '<H',  0x3FC+(2*31),(None, None,                           ('Management',  None)) ),
                                    })
SETTING_13_1_0_1['flag6'][1].update ({
        'sen5x_passive_mode':       (HARDWARE.ESP,   '<L', (0xF74,1,10), (None, None,                           ('SetOption',   '"SO156 {}".format($)')) ),
                                    })
# ======================================================================
SETTING_13_1_0_2 = copy.deepcopy(SETTING_13_1_0_1)
SETTING_13_1_0_2.update             ({
    'hdmi_addr':                    (HARDWARE.ESP,   '<H',  0x73B,       (None, None,                           ('Hdmi',      '"HdmiAddr {}".format($)')) ),
    'hdmi_cec_device_type':         (HARDWARE.ESP,   'B',   0xF61,       (None, None,                           ('Hdmi',      '"HdmiType {}".format($)')) ),
                                    })
# ======================================================================
SETTING_13_1_0_4 = copy.copy(SETTING_13_1_0_2)
SETTING_13_1_0_4.update             ({
    'windmeter_measure_intvl':      (HARDWARE.ESP,   'B',   0xF63,       (None, None,                           ('Sensor',      '"Sensor68 6,{}".format($)')) ),
                                    })
# ======================================================================
SETTING_13_2_0_1 = copy.deepcopy(SETTING_13_1_0_4)
SETTING_13_2_0_1['flag6'][1].update ({
        'neopool_outputsensitive':  (HARDWARE.ESP,   '<L', (0xF74,1,11), (None, None,                           ('SetOption',   '"SO157 {}".format($)')) ),
                                    })
# ======================================================================
SETTING_13_2_0_2 = copy.deepcopy(SETTING_13_2_0_1)
SETTING_13_2_0_2.update             ({
    # xsns_83_neopool.ino NeoPool settings (NEOPOOL_SETTING_VERSION 0x0100), file /.snsset083 (not part of the Tasmota backup)
    '/.snsset083':              (HARDWARE.ESP, {
        'crc32':                    (HARDWARE.ESP, '<L',  0x000, (None, None, (VIRTUAL, None)), (False, False)),
        'version':                  (HARDWARE.ESP, '<H',  0x004, (None, None, (VIRTUAL, None))),
        'resolution':               (HARDWARE.ESP, {
            'ph':                   (HARDWARE.ESP, '<H', (0x006,2,0), (None, None, (VIRTUAL, None))),
            'cl':                   (HARDWARE.ESP, '<H', (0x006,2,2), (None, None, (VIRTUAL, None))),
            'ion':                  (HARDWARE.ESP, '<H', (0x006,2,4), (None, None, (VIRTUAL, None))),
                                    }, 0x006, (None, None, (VIRTUAL, None)), (None, None) ),
        'result':                   (HARDWARE.ESP, 'B',   0x008, (None, None, (VIRTUAL, None))),
        'npteleperiod':             (HARDWARE.ESP, '<H',  0x00A, (None, None, (VIRTUAL, None))),
                                },  0x000, (None, None, (VIRTUAL, None)), (None, None) ),
                                    })
# ======================================================================
SETTING_13_2_0_3 = copy.deepcopy(SETTING_13_2_0_2)
SETTING_13_2_0_3[SETTINGVAR][HARDWARE.hstr(HARDWARE.ESP)].pop()    # SET_MAX
SETTING_13_2_0_3[SETTINGVAR][HARDWARE.hstr(HARDWARE.ESP32)].pop()  # SET_MAX
SETTING_13_2_0_3[SETTINGVAR][HARDWARE.hstr(HARDWARE.ESP82)].pop()  # SET_MAX
SETTING_13_2_0_3[SETTINGVAR][HARDWARE.hstr(HARDWARE.ESP)].extend(['SET_CANVAS'])
SETTING_13_2_0_3[SETTINGVAR][HARDWARE.hstr(HARDWARE.ESP82)].extend(['SET_CANVAS'])
SETTING_13_2_0_3[SETTINGVAR][HARDWARE.hstr(HARDWARE.ESP32)].extend(['SET_CANVAS'])
SETTING_13_2_0_3[SETTINGVAR][HARDWARE.hstr(HARDWARE.ESP)].extend(['SET_MAX'])
SETTING_13_2_0_3[SETTINGVAR][HARDWARE.hstr(HARDWARE.ESP82)].extend(['SET_MAX'])
SETTING_13_2_0_3[SETTINGVAR][HARDWARE.hstr(HARDWARE.ESP32)].extend(['SET_MAX'])
SETTING_13_2_0_3.update             ({
    'webcanvas':                    (HARDWARE.ESP82, '699s',(0x017,'SET_CANVAS'),
                                                                         (None,  None,                          ('Wifi',        '"WebCanvas {}".format("\\"" if len($) == 0 else $$)')) ),
    'webcanvas32':                  (HARDWARE.ESP32, '699s',(0x017,'SET_CANVAS'),
                                                                         (None,  None,                          ('Wifi',        '"WebCanvas {}".format("\\"" if len($) == 0 else $)')) ),
                                    })
# ======================================================================
SETTING_13_3_0_2 = copy.deepcopy(SETTING_13_2_0_3)
SETTING_13_3_0_2['mbflag2'][1].update({
        'FTP_Mode':                 (HARDWARE.ESP,   '<L', (0xFD8,2,24), (None, '0 <= $ <= 2',                  ('Usf',         '"UfsFTP {}".format($)')) ),
                                    })
# ======================================================================
SETTING_13_3_0_5 = copy.deepcopy(SETTING_13_3_0_2)
SETTING_13_3_0_5['flag6'][1].update ({
        'mqtt_disable_modbus':      (HARDWARE.ESP,   '<L', (0xF74,1,12), (None, None,                           ('SetOption',   '"SO158 {}".format($)')) ),
        'counter_both_edges':       (HARDWARE.ESP,   '<L', (0xF74,1,13), (None, None,                           ('SetOption',   '"SO159 {}".format($)')) ),
                                    })
# ======================================================================
SETTING_13_4_0_1 = copy.deepcopy(SETTING_13_3_0_5)
SETTING_13_4_0_1.update             ({
    # xsns_114_amsx915.ino amsx915data_t (AMSX915_VERSION 0x0100), file /.snsset114 (not part of the Tasmota backup)
    '/.snsset114':              (HARDWARE.ESP, {
        'crc32':                    (HARDWARE.ESP, '<L',  0x000, (None, None, (VIRTUAL, None)), (False, False)),
        'version':                  (HARDWARE.ESP, '<H',  0x004, (None, None, (VIRTUAL, None))),
        'pmin':                     (HARDWARE.ESP, '<h',  0x006, (None, None, (VIRTUAL, None))),
        'pmax':                     (HARDWARE.ESP, '<h',  0x008, (None, None, (VIRTUAL, None))),
        'pressure':                 (HARDWARE.ESP, '<f',  0x00C, (None, None, (VIRTUAL, None)), float32read),
        'temperature':              (HARDWARE.ESP, '<f',  0x010, (None, None, (VIRTUAL, None)), float32read),
        'sensor_present':           (HARDWARE.ESP, 'B',   0x014, (None, None, (VIRTUAL, None))),
        'meas_valid':               (HARDWARE.ESP, 'B',   0x015, (None, None, (VIRTUAL, None))),
        'cnt':                      (HARDWARE.ESP, 'B',   0x016, (None, None, (VIRTUAL, None))),
                                },  0x000, (None, None, (VIRTUAL, None)), (None, None) ),
                                    })
# ======================================================================
SETTING_13_4_0_4 = copy.copy(SETTING_13_4_0_1)
SETTING_13_4_0_4.update             ({
     'power_lock':                  (HARDWARE.ESP,   '<L',  0xF9C,       (None, None,                           ('Control',     '"PowerLock0 0" if 0==int($) else "PowerLock0 1" if 0xffffffff==int($) else list("PowerLock{} {}".format(i+1, (int($)>>i & 1) ) for i in range(0, 32))')) ),
                                    })
# ======================================================================
SETTING_14_0_0_2 = copy.deepcopy(SETTING_13_4_0_4)
SETTING_14_0_0_2[SETTINGVAR][HARDWARE.hstr(HARDWARE.ESP)].pop()    # SET_MAX
SETTING_14_0_0_2[SETTINGVAR][HARDWARE.hstr(HARDWARE.ESP32)].pop()  # SET_MAX
SETTING_14_0_0_2[SETTINGVAR][HARDWARE.hstr(HARDWARE.ESP82)].pop()  # SET_MAX
SETTING_14_0_0_2[SETTINGVAR][HARDWARE.hstr(HARDWARE.ESP)].extend(['SET_TELEGRAM_FINGERPRINT'])
SETTING_14_0_0_2[SETTINGVAR][HARDWARE.hstr(HARDWARE.ESP82)].extend(['SET_TELEGRAM_FINGERPRINT'])
SETTING_14_0_0_2[SETTINGVAR][HARDWARE.hstr(HARDWARE.ESP32)].extend(['SET_TELEGRAM_FINGERPRINT'])
SETTING_14_0_0_2[SETTINGVAR][HARDWARE.hstr(HARDWARE.ESP)].extend(['SET_MAX'])
SETTING_14_0_0_2[SETTINGVAR][HARDWARE.hstr(HARDWARE.ESP82)].extend(['SET_MAX'])
SETTING_14_0_0_2[SETTINGVAR][HARDWARE.hstr(HARDWARE.ESP32)].extend(['SET_MAX'])
SETTING_14_0_0_2.update             ({
    'telegram_fingerprint':         (HARDWARE.ESP,   '699s',(0x017,'SET_TELEGRAM_FINGERPRINT'),
                                                                         (None, None,                           ('Telegram',    '"TmFingerprint {}".format("1" if len($) == 0 else $)')) ),
                                    })
SETTING_14_0_0_2['sbflag1'][1].update({
        'telegram_disable_af':      (HARDWARE.ESP,   '<L', (0xFA0,1,12), (None, '0 <= $ <= 1',                  ('Telegram',    '"TmState {}".format($+6)')) ),
                                    })
# ======================================================================
SETTING_14_0_0_4 = copy.copy(SETTING_14_0_0_2)
SETTING_14_0_0_4.update             ({
    'tcp_baudrate':                 (HARDWARE.ESP,   '<H',  0x540,       (None, None,                           ('Serial',      '"TCPBaudrate {}".format($)')), ('$ * 1200','$ // 1200') ),
                                    })
# ======================================================================
SETTING_14_1_0_2 = copy.deepcopy(SETTING_14_0_0_4)
SETTING_14_1_0_2['sbflag1'][1].pop('serbridge_console',None)
SETTING_14_1_0_2.update             ({
    'sserial_mode':                 (HARDWARE.ESP,   'B',   0xF41,       (None, '0 <= $ <= 3',                  ('Serial',      '"SSerialMode {}".format($)')) ),
                                    })
# ======================================================================
SETTING_14_1_0_3 = copy.copy(SETTING_14_1_0_2)
SETTING_14_1_0_3.pop('energy_max_power_safe_limit',None)
SETTING_14_1_0_3.pop('energy_max_power_safe_limit_hold',None)
SETTING_14_1_0_3.pop('energy_max_power_safe_limit_window',None)
SETTING_14_1_0_3.update             ({
    # xdrv_03_esp32_energy.ino tEnergySettings (XDRV_03_VERSION 0x0102) with phase[], file /.drvset003 appended to the config data
    '/.drvset003':              (HARDWARE.ESP32, {
        'crc32':                    (HARDWARE.ESP32, '<L',  0x000, (None, None, (VIRTUAL, None)), (False, False)),
        'version':                  (HARDWARE.ESP32, '<H',  0x004, (None, None, (VIRTUAL, None))),
        'energy_kWhdoy':            (HARDWARE.ESP32, '<H',  0x006, (None, None, (VIRTUAL, None))),
        'energy_kWhtotal_time':     (HARDWARE.ESP32, '<L',  0x008, (None, None, (VIRTUAL, None))),
        'flag':                     (HARDWARE.ESP32, '<H',  0x00C, (None, None, (VIRTUAL, None))),
        'gui_display':              (HARDWARE.ESP32, 'B',   0x00E, (None, None, (VIRTUAL, None))),
        'gui_cols':                 (HARDWARE.ESP32, 'B',   0x00F, (None, None, (VIRTUAL, None))),
        'spare32_1':                (HARDWARE.ESP32, '<L',  0x010, (None, None, (VIRTUAL, None))),
        'spare32_2':                (HARDWARE.ESP32, '<L',  0x014, (None, None, (VIRTUAL, None))),
        'spare32_3':                (HARDWARE.ESP32, '<L',  0x018, (None, None, (VIRTUAL, None))),
        'spare32_4':                (HARDWARE.ESP32, '<L',  0x01C, (None, None, (VIRTUAL, None))),
        'power_calibration':        (HARDWARE.ESP32, '<L',  0x020, ([8], None, (VIRTUAL, None))),
        'voltage_calibration':      (HARDWARE.ESP32, '<L',  0x040, ([8], None, (VIRTUAL, None))),
        'current_calibration':      (HARDWARE.ESP32, '<L',  0x060, ([8], None, (VIRTUAL, None))),
        'frequency_calibration':    (HARDWARE.ESP32, '<L',  0x080, ([8], None, (VIRTUAL, None))),
        'energy_today_kWh':         (HARDWARE.ESP32, '<f',  0x0A0, ([8], None, (VIRTUAL, None)), float32read),
        'energy_yesterday_kWh':     (HARDWARE.ESP32, '<f',  0x0C0, ([8], None, (VIRTUAL, None)), float32read),
        'energy_total_kWh':         (HARDWARE.ESP32, '<f',  0x0E0, ([8], None, (VIRTUAL, None)), float32read),
        'energy_export_kWh':        (HARDWARE.ESP32, '<f',  0x100, ([8], None, (VIRTUAL, None)), float32read),
        'power_delta':              (HARDWARE.ESP32, '<H',  0x120, ([8], None, (VIRTUAL, None))),
        'tariff':                   (HARDWARE.ESP32, '<H',  0x130, ([4, 2], None, (VIRTUAL, None))),
        'energy_usage':             (HARDWARE.ESP32, {
            'usage_total_kWh':          (HARDWARE.ESP32, '<f',  0x140, ([4], None, (VIRTUAL, None)), float32read),
            'return_total_kWh':         (HARDWARE.ESP32, '<f',  0x150, ([4], None, (VIRTUAL, None)), float32read),
            'last_return_total_kWh':    (HARDWARE.ESP32, '<f',  0x160, (None, None, (VIRTUAL, None)), float32read),
            'last_usage_total_kWh':     (HARDWARE.ESP32, '<f',  0x164, (None, None, (VIRTUAL, None)), float32read),
                                    }, 0x140, (None, None, (VIRTUAL, None)), (None, None) ),
        'phase':                    (HARDWARE.ESP32, {
            'min_voltage':              (HARDWARE.ESP32, '<H',  0x168, (None, None, (VIRTUAL, None))),
            'max_voltage':              (HARDWARE.ESP32, '<H',  0x16A, (None, None, (VIRTUAL, None))),
            'min_current':              (HARDWARE.ESP32, '<H',  0x16C, (None, None, (VIRTUAL, None))),
            'max_current':              (HARDWARE.ESP32, '<H',  0x16E, (None, None, (VIRTUAL, None))),
            'min_power':                (HARDWARE.ESP32, '<H',  0x170, (None, None, (VIRTUAL, None))),
            'max_power':                (HARDWARE.ESP32, '<H',  0x172, (None, None, (VIRTUAL, None))),
            'max_power_limit':          (HARDWARE.ESP32, '<H',  0x174, (None, None, (VIRTUAL, None))),
            'max_power_limit_hold':     (HARDWARE.ESP32, '<H',  0x176, (None, None, (VIRTUAL, None))),
            'max_power_limit_window':   (HARDWARE.ESP32, '<H',  0x178, (None, None, (VIRTUAL, None))),
            'max_energy':               (HARDWARE.ESP32, '<H',  0x17A, (None, None, (VIRTUAL, None))),
            'max_energy_start':         (HARDWARE.ESP32, '<H',  0x17C, (None, None, (VIRTUAL, None))),
                                    }, 0x168, ([8], None, (VIRTUAL, None)), (None, None) ),
                                },  0x000, (None, None, (VIRTUAL, None)), (None, None) ),
                                    })
# ======================================================================
SETTING_14_1_0_4 = copy.deepcopy(SETTING_14_1_0_3)
SETTING_14_1_0_4.update             ({
    # xsns_83_neopool.ino TNeoPoolSettings (NEOPOOL_SETTING_VERSION 0x0100), file /.snsset083 (not part of the Tasmota backup)
    '/.snsset083':              (HARDWARE.ESP, {
        'crc32':                    (HARDWARE.ESP, '<L',  0x000, (None, None, (VIRTUAL, None)), (False, False)),
        'version':                  (HARDWARE.ESP, '<H',  0x004, (None, None, (VIRTUAL, None))),
        'flags':                    (HARDWARE.ESP, {
            'ph':                   (HARDWARE.ESP, '<H', (0x006,2,0), (None, None, (VIRTUAL, None))),
            'cl':                   (HARDWARE.ESP, '<H', (0x006,2,2), (None, None, (VIRTUAL, None))),
            'ion':                  (HARDWARE.ESP, '<H', (0x006,2,4), (None, None, (VIRTUAL, None))),
            'range_check':          (HARDWARE.ESP, '<H', (0x006,1,6), (None, None, (VIRTUAL, None))),
            'conn_stat':            (HARDWARE.ESP, '<H', (0x006,1,7), (None, None, (VIRTUAL, None))),
                                    }, 0x006, (None, None, (VIRTUAL, None)), (None, None) ),
        'result':                   (HARDWARE.ESP, 'B',   0x008, (None, None, (VIRTUAL, None))),
        'npteleperiod':             (HARDWARE.ESP, '<H',  0x00A, (None, None, (VIRTUAL, None))),
                                },  0x000, (None, None, (VIRTUAL, None)), (None, None) ),
                                    })
# ======================================================================
SETTING_14_2_0_3 = copy.deepcopy(SETTING_14_1_0_4)
SETTING_14_2_0_3['flag3'][1].pop('tuya_dimmer_min_limit',None)
SETTING_14_2_0_3['flag3'][1].update  ({
        'sb_receive_invert':        (HARDWARE.ESP,   '<L', (0x3A0,1,19), (None, None,                           ('SetOption',   '"SO69 {}".format($)')) ),
                                    })
# ======================================================================
SETTING_14_2_0_4 = copy.copy(SETTING_14_2_0_3)
SETTING_14_2_0_4.update             ({
    'weight_precision':             (HARDWARE.ESP,   'B',   0x532,       (None, '0 <= $ <= 10',                 ('Management',  None)) ),
                                    })
# ======================================================================
SETTING_14_2_0_6 = copy.deepcopy(SETTING_14_2_0_4)
SETTING_14_2_0_6['sbflag1'][1].update({
        'dali_web':                 (HARDWARE.ESP,   '<L', (0xFA0,1,13), (None, '0 <= $ <= 1',                  ('Light',       '"DaliWeb {}".format($)')) ),
                                    })
# ======================================================================
SETTING_14_3_0_2 = copy.deepcopy(SETTING_14_2_0_6)
SETTING_14_3_0_2['sbflag1'][1].pop('dali_web',None)
SETTING_14_3_0_2['sbflag1'][1].update({
        'dali_light':               (HARDWARE.ESP,   '<L', (0xFA0,1,13), (None, '0 <= $ <= 1',                  ('Light',       '"DaliLight {}".format($)')) ),
                                    })
SETTING_14_3_0_2['flag6'][1].update ({
        'ld2410_use_pin':           (HARDWARE.ESP,   '<L', (0xF74,1,14), (None, None,                           ('SetOption',   '"SO160 {}".format($)')) ),
        'disable_slider_updates':   (HARDWARE.ESP,   '<L', (0xF74,1,15), (None, None,                           ('SetOption',   '"SO161 {}".format($)')) ),
                                    })
# ======================================================================
SETTING_14_3_0_4 = copy.deepcopy(SETTING_14_3_0_2)
SETTING_14_3_0_4['mbflag2'][1].update({
        'dali_group_sliders':       (HARDWARE.ESP,   '<L', (0xFD8,5,19), (None, '0 <= $ <= 16',                  ('Light',      '"DaliGroupSliders {}".format($)')) ),
                                    })
# ======================================================================
SETTING_14_3_0_5 = copy.deepcopy(SETTING_14_3_0_4)
SETTING_14_3_0_5['flag6'][1].pop('disable_slider_updates',None)
SETTING_14_3_0_5.update             ({
    'ms5837_pressure_offset':       (HARDWARE.ESP,   'f',   0xF6C,       (None, None,                           ('Sensor',      '"Sensor116 {}".format($)')), ),
                                    })
SETTING_14_3_0_5.update              ({
    'web_color2':                   (HARDWARE.ESP,   '3B',  0xEA0,       ([2],  None,                           ('Wifi',        '"WebColor{} {}{:06x}".format(#+19,chr(35),int($,0))')), '"0x{:06x}".format($)' ),
                                    })
# ======================================================================
SETTING_14_3_0_7 = copy.deepcopy(SETTING_14_3_0_5)
SETTING_14_3_0_7.pop('interlock_esp32',None)
SETTING_14_3_0_7.update             ({
    'interlock':                    (HARDWARE.ESP,   '<L',  0x4D0,       ([16], None,                           ('Control',     '"Interlock "+" ".join(",".join(str(i+1) for i in range(0,8) if j & (1<<i) ) for j in @["interlock"])')), '"0x{:08x}".format($)' ),
    'switchmode':                   (HARDWARE.ESP82, 'B',   0x4A8,       ([32], '0 <= $ <= 16',                 ('Control',     '"SwitchMode{} {}".format(#+1,$)')) ),
    'switchmode_esp32':             (HARDWARE.ESP32, 'B',   0x4A8,       ([32], '0 <= $ <= 16',                 ('Control',     '"SwitchMode{} {}".format(#+1,$)')) ),
    'shutter_tilt_config':          (HARDWARE.ESP,   'b',   0x510,       ([5,4],None,                           ('Shutter',     'list("ShutterTiltConfig{} {}".format(k+1, list(",".join(str(@["shutter_tilt_config"][i][j]) for i in range(0, len(@["shutter_tilt_config"]))) for j in range(0, len(@["shutter_tilt_config"][0])))[k]) for k in range(0,len(@["shutter_tilt_config"][0])))')) ),
    'knx_CB_registered':            (HARDWARE.ESP,   'B',   0x533,       (None, None,                           ('KNX',         None)) ),
    'shutter_tilt_pos':             (HARDWARE.ESP,   'b',   0x534,       ([4],  None,                           ('Shutter',     None)) ),
    'influxdb_period':              (HARDWARE.ESP,   '<H',  0x538,       (None, '0 <= $ <= 3600',               ('Management',  '"IfxPeriod {}".format($)')) ),
    'rf_duplicate_time':            (HARDWARE.ESP,   '<H',  0x53A,       (None, '10 <= $ <= 65535',             ('Rf',          '"RfTimeOut {}".format($)')) ),
    'global_sensor_index':          (HARDWARE.ESP,   'B',   0x53C,       ([3], '0 <= $ <= 251',                 ('Sensor',      None)) ),
                                    })
SETTING_14_3_0_7['flag6'][1].update ({
        'gui_no_state_text':        (HARDWARE.ESP,   '<L', (0xF74,1,15), (None, None,                           ('SetOption',   '"SO161 {}".format($)')) ),
        'no_export_energy_today':   (HARDWARE.ESP,   '<L', (0xF74,1,16), (None, None,                           ('SetOption',   '"SO162 {}".format($)')) ),
                                    })
# ======================================================================
SETTING_14_4_1_1 = copy.deepcopy(SETTING_14_3_0_7)
SETTING_14_4_1_1['flag6'][1].update ({
        'gui_device_name':          (HARDWARE.ESP,   '<L', (0xF74,1,17), (None, None,                           ('SetOption',   '"SO163 {}".format($)')) ),
                                    })
# ======================================================================
SETTING_14_4_1_2 = copy.deepcopy(SETTING_14_4_1_1)
SETTING_14_4_1_2.update             ({
    'light_pixels':                 (HARDWARE.ESP,   '<H', (0x496,15,0), (None, '1 <= $ <= 512',                ('Light',       '"Pixels {}".format($)')) ),
    'light_pixels_reverse':         (HARDWARE.ESP,   '<H', (0x496,1,15), (None, None,                           ('Light',       None)) ),
    'light_pixels_height_1':        (HARDWARE.ESP,   '<H', (0xEC4,15,0), (None, None,                           ('Light',       None)) ),
    'light_pixels_alternate':       (HARDWARE.ESP,   '<H', (0xEC4,1,15), (None, None,                           ('Light',       None)) ),
    'filelog_level':                (HARDWARE.ESP,   'B',   0x53F,       (None, '0 <= $ <= 14',                 ('Management',  '"FileLog {}".format($)')) ),
                                    })
SETTING_14_4_1_2['mbflag2'][1].update({
        'log_file_idx':             (HARDWARE.ESP,   '<L', (0xFD8,4,0),  (None, None,                           ('System',      None)) ),
                                    })
# ======================================================================
SETTING_14_4_1_3 = copy.deepcopy(SETTING_14_4_1_2)
SETTING_14_4_1_3['mbflag2'][1].update({
        'light_pixels_order':       (HARDWARE.ESP,   '<L', (0xFD8,3,4),  (None, None,                           ('Light',       '"PixelType {}".format(($ & 0x7) | (@["mbflag2"]["light_pixels_w_first"] >> 3) | (@["mbflag2"]["light_pixels_rgbw"] >> 4) )')) ),
        'light_pixels_rgbw':        (HARDWARE.ESP,   '<L', (0xFD8,1,7),  (None, None,                           ('Light',       None)) ),
        'light_pixels_w_first':     (HARDWARE.ESP,   '<L', (0xFD8,1,8),  (None, None,                           ('Light',       None)) ),
                                    })
# ======================================================================
SETTING_14_4_1_4 = copy.deepcopy(SETTING_14_4_1_3)
SETTING_14_4_1_4['flag6'][1].update ({
        'wizmote_enabled':          (HARDWARE.ESP,   '<L', (0xF74,1,18), (None, None,                           ('SetOption',   '"SO164 {}".format($)')) ),
                                    })
# ======================================================================
SETTING_14_6_0_1 = copy.deepcopy(SETTING_14_4_1_4)
SETTING_14_6_0_1['mbflag2'][1].update({
        'json_pretty_print':        (HARDWARE.ESP,   '<L', (0xFD8,3,16), (None, '0 <= $ <= 7',                  ('Control',     '"JsonPP {}".format($)')) ),
                                    })
# ======================================================================
SETTING_15_0_1_2 = copy.deepcopy(SETTING_14_6_0_1)
SETTING_15_0_1_2.update             ({
    'domoticz_relay_idx':           (HARDWARE.ESP ^ (HARDWARE.ESP32P4 | HARDWARE.ESP32S31),
                                                     '<L',  0x344,       ([4],  None,                           ('Domoticz',    '"DzIdx{} {}".format(#+1,$)')) ),
    'domoticz_key_idx':             (HARDWARE.ESP ^ (HARDWARE.ESP32P4 | HARDWARE.ESP32S31),
                                                     '<L',  0x354,       ([4],  None,                           ('Domoticz',    '"DzKeyIdx{} {}".format(#+1,$)')) ),
    'domoticz_switch_idx':          (HARDWARE.ESP ^ (HARDWARE.ESP32S2 | HARDWARE.ESP32S3 | HARDWARE.ESP32P4 | HARDWARE.ESP32S31),
                                                     '<H',  0x454,       ([4],  None,                           ('Domoticz',    '"DzSwitchIdx{} {}".format(#+1,$)')) ),
    'domoticz_sensor_idx':          (HARDWARE.ESP ^ (HARDWARE.ESP32S2 | HARDWARE.ESP32S3 | HARDWARE.ESP32P4 | HARDWARE.ESP32S31),
                                                     '<H',  0x45C,       ([12], None,                           ('Domoticz',    '"DzSensorIdx{} {}".format(#+1,$)')) ),
    'energy_power_calibration':     (HARDWARE.ESPnP4S31,'<L',  0x364,    (None, '1000 <= $ <= 32000',           ('Power',       '"PowerCal {}".format($)')) ),
    'energy_voltage_calibration':   (HARDWARE.ESPnP4S31,'<L',  0x368,    (None, '1000 <= $ <= 32000',           ('Power',       '"VoltageCal {}".format($)')) ),
    'energy_current_calibration':   (HARDWARE.ESPnP4S31,'<L',  0x36C,    (None, '1000 <= $ <= 32000',           ('Power',       '"CurrentCal {}".format($)')) ),
    'energy_power_calibration2':    (HARDWARE.ESPnP4S31,'<L',  0x370,    (None, None,                           ('Power',       '"PowerSet2 {}".format($)')) ),
    'energy_voltage_calibration2':  (HARDWARE.ESPnP4S31,'<L',  0x374,    (None, None,                           ('Power',       '"VoltageSet2 {}".format($)')) ),
    'energy_current_calibration2':  (HARDWARE.ESPnP4S31,'<L',  0x378,    (None, None,                           ('Power',       '"CurrentSet2 {}".format($)')) ),
    'energy_max_power':             (HARDWARE.ESPnP4S31,'<H',  0x37C,    (None, None,                           ('Power',       '"PowerHigh {}".format($)')) ),
    'energy_min_voltage':           (HARDWARE.ESPnP4S31,'<H',  0x37E,    (None, None,                           ('Power',       '"VoltageLow {}".format($)')) ),
    'energy_max_voltage':           (HARDWARE.ESPnP4S31,'<H',  0x380,    (None, None,                           ('Power',       '"VoltageHigh {}".format($)')) ),
    'energy_min_current':           (HARDWARE.ESPnP4S31,'<H',  0x382,    (None, None,                           ('Power',       '"CurrentLow {}".format($)')) ),
    'energy_max_current':           (HARDWARE.ESPnP4S31,'<H',  0x384,    (None, None,                           ('Power',       '"CurrentHigh {}".format($)')) ),
    'energy_max_power_limit':       (HARDWARE.ESPnP4S31,'<H',  0x386,    (None, None,                           ('Power',       '"MaxPower {}".format($)')) ),
    'energy_max_power_limit_hold':  (HARDWARE.ESPnP4S31,'<H',  0x388,    (None, None,                           ('Power',       '"MaxPowerHold {}".format($)')) ),
    'energy_max_power_limit_window':(HARDWARE.ESPnP4S31,'<H',  0x38A,    (None, None,                           ('Power',       '"MaxPowerWindow {}".format($)')) ),
    'energy_max_energy':            (HARDWARE.ESPnP4S31,'<H',  0x392,    (None, None,                           ('Power',       '"MaxEnergy {}".format($)')) ),
    'energy_max_energy_start':      (HARDWARE.ESPnP4S31,'<H',  0x394,    (None, None,                           ('Power',       '"MaxEnergyStart {}".format($)')) ),
    'mqtt_retry':                   (HARDWARE.ESPnP4S31,'<H',  0x396,    (None, '10 <= $ <= 32000',             ('MQTT',        '"MqttRetry {}".format($)')) ),
    'poweronstate':                 (HARDWARE.ESPnP4S31,'B',   0x398,    (None, '0 <= $ <= 5',                  ('Control',     '"PowerOnState {}".format($)')) ),
    'last_module':                  (HARDWARE.ESPnP4S31,'B',   0x399,    (None, None,                           (INTERNAL,      None)) ),
    'blinktime':                    (HARDWARE.ESPnP4S31,'<H',  0x39A,    (None, '2 <= $ <= 3600',               ('Control',     '"BlinkTime {}".format($)')) ),
    'blinkcount':                   (HARDWARE.ESPnP4S31,'<H',  0x39C,    (None, '0 <= $ <= 32000',              ('Control',     '"BlinkCount {}".format($)')) ),
    'light_rotation':               (HARDWARE.ESPnP4S31,'<H',  0x39E,    (None, None,                           ('Light',       '"Rotation {}".format($)')) ),
    'flag3':                        (HARDWARE.ESPnP4S31, {
        'user_esp8285_enable':      (HARDWARE.ESPnP4S31,'<L', (0x3A0,1, 1), (None, None,                        ('SetOption',   '"SO51 {}".format($)')) ),
        'time_append_timezone':     (HARDWARE.ESPnP4S31,'<L', (0x3A0,1, 2), (None, None,                        ('SetOption',   '"SO52 {}".format($)')) ),
        'gui_hostname_ip':          (HARDWARE.ESPnP4S31,'<L', (0x3A0,1, 3), (None, None,                        ('SetOption',   '"SO53 {}".format($)')) ),
        'tuya_apply_o20':           (HARDWARE.ESPnP4S31,'<L', (0x3A0,1, 4), (None, None,                        ('SetOption',   '"SO54 {}".format($)')) ),
        'mdns_enabled':             (HARDWARE.ESPnP4S31,'<L', (0x3A0,1, 5), (None, None,                        ('SetOption',   '"SO55 {}".format($)')) ),
        'use_wifi_scan':            (HARDWARE.ESPnP4S31,'<L', (0x3A0,1, 6), (None, None,                        ('SetOption',   '"SO56 {}".format($)')) ),
        'use_wifi_rescan':          (HARDWARE.ESPnP4S31,'<L', (0x3A0,1, 7), (None, None,                        ('SetOption',   '"SO57 {}".format($)')) ),
        'receive_raw':          	(HARDWARE.ESPnP4S31,'<L', (0x3A0,1, 8), (None, None,                        ('SetOption',   '"SO58 {}".format($)')) ),
        'hass_tele_on_power':       (HARDWARE.ESPnP4S31,'<L', (0x3A0,1, 9), (None, None,                        ('SetOption',   '"SO59 {}".format($)')) ),
        'sleep_normal':             (HARDWARE.ESPnP4S31,'<L', (0x3A0,1,10), (None, None,                        ('SetOption',   '"SO60 {}".format($)')) ),
        'button_switch_force_local':(HARDWARE.ESPnP4S31,'<L', (0x3A0,1,11), (None, None,                        ('SetOption',   '"SO61 {}".format($)')) ),
        'no_hold_retain':           (HARDWARE.ESPnP4S31,'<L', (0x3A0,1,12), (None, None,                        ('SetOption',   '"SO62 {}".format($)')) ),
        'no_power_feedback':        (HARDWARE.ESPnP4S31,'<L', (0x3A0,1,13), (None, None,                        ('SetOption',   '"SO63 {}".format($)')) ),
        'use_underscore':           (HARDWARE.ESPnP4S31,'<L', (0x3A0,1,14), (None, None,                        ('SetOption',   '"SO64 {}".format($)')) ),
        'fast_power_cycle_disable': (HARDWARE.ESPnP4S31,'<L', (0x3A0,1,15), (None, None,                        ('SetOption',   '"SO65 {}".format($)')) ),
        'tuya_serial_mqtt_publish': (HARDWARE.ESPnP4S31,'<L', (0x3A0,1,16), (None, None,                        ('SetOption',   '"SO66 {}".format($)')) ),
        'buzzer_enable':            (HARDWARE.ESPnP4S31,'<L', (0x3A0,1,17), (None, None,                        ('SetOption',   '"SO67 {}".format($)')) ),
        'pwm_multi_channels':       (HARDWARE.ESPnP4S31,'<L', (0x3A0,1,18), (None, None,                        ('SetOption',   '"SO68 {}".format($)')) ),
        'sb_receive_invert':        (HARDWARE.ESPnP4S31,'<L', (0x3A0,1,19), (None, None,                        ('SetOption',   '"SO69 {}".format($)')) ),
        'dds2382_model':            (HARDWARE.ESPnP4S31,'<L', (0x3A0,1,21), (None, None,                        ('SetOption',   '"SO71 {}".format($)')) ),
        'hardware_energy_total':    (HARDWARE.ESPnP4S31,'<L', (0x3A0,1,22), (None, None,                        ('SetOption',   '"SO72 {}".format($)')) ),
        'mqtt_buttons':             (HARDWARE.ESPnP4S31,'<L', (0x3A0,1,23), (None, None,                        ('SetOption',   '"SO73 {}".format($)')) ),
        'ds18x20_internal_pullup':  (HARDWARE.ESPnP4S31,'<L', (0x3A0,1,24), (None, None,                        ('SetOption',   '"SO74 {}".format($)')) ),
        'grouptopic_mode':          (HARDWARE.ESPnP4S31,'<L', (0x3A0,1,25), (None, None,                        ('SetOption',   '"SO75 {}".format($)')) ),
        'bootcount_update':         (HARDWARE.ESPnP4S31,'<L', (0x3A0,1,26), (None, None,                        ('SetOption',   '"SO76 {}".format($)')) ),
        'slider_dimmer_stay_on':    (HARDWARE.ESPnP4S31,'<L', (0x3A0,1,27), (None, None,                        ('SetOption',   '"SO77 {}".format($)')) ),
        'counter_reset_on_tele':    (HARDWARE.ESPnP4S31,'<L', (0x3A0,1,29), (None, None,                        ('SetOption',   '"SO79 {}".format($)')) ),
        'shutter_mode':             (HARDWARE.ESPnP4S31,'<L', (0x3A0,1,30), (None, None,                        ('SetOption',   '"SO80 {}".format($)')) ),
        'pcf8574_ports_inverted':   (HARDWARE.ESPnP4S31,'<L', (0x3A0,1,31), (None, None,                        ('SetOption',   '"SO81 {}".format($)')) ),
                                    },                      0x3A0,       (None, None,                           (VIRTUAL,       None)), (None, None) ),
    'energy_kWhdoy':                (HARDWARE.ESPnP4S31,'<H',  0x3A4,    (None, None,                           ('Power',       None)) ),
    'energy_min_power':             (HARDWARE.ESPnP4S31,'<H',  0x3A6,    (None, None,                           ('Power',       '"PowerLow {}".format($)')) ),

    # ESP32-P4
    'energy_power_calibration_esp32p4':
                                    (HARDWARE.ESP32P4S31,
                                                     '<L',  0x344,       (None, '1000 <= $ <= 32000',           ('Power',       '"PowerCal {}".format($)')) ),
    'energy_voltage_calibration_esp32p4':
                                    (HARDWARE.ESP32P4S31,
                                                     '<L',  0x348,       (None, '1000 <= $ <= 32000',           ('Power',       '"VoltageCal {}".format($)')) ),
    'energy_current_calibration_esp32p4':
                                    (HARDWARE.ESP32P4S31,
                                                     '<L',  0x34C,       (None, '1000 <= $ <= 32000',           ('Power',       '"CurrentCal {}".format($)')) ),
    'energy_power_calibration2_esp32p4':
                                    (HARDWARE.ESP32P4S31,
                                                     '<L',  0x350,       (None, None,                           ('Power',       '"PowerSet2 {}".format($)')) ),
    'energy_voltage_calibration2_esp32p4':
                                    (HARDWARE.ESP32P4S31,
                                                     '<L',  0x354,       (None, None,                           ('Power',       '"VoltageSet2 {}".format($)')) ),
    'energy_current_calibration2_esp32p4':
                                    (HARDWARE.ESP32P4S31,
                                                     '<L',  0x358,       (None, None,                           ('Power',       '"CurrentSet2 {}".format($)')) ),
    'energy_max_power_esp32p4':     (HARDWARE.ESP32P4S31,
                                                     '<H',  0x35C,       (None, None,                           ('Power',       '"PowerHigh {}".format($)')) ),
    'energy_min_voltage_esp32p4':   (HARDWARE.ESP32P4S31,
                                                     '<H',  0x35E,       (None, None,                           ('Power',       '"VoltageLow {}".format($)')) ),
    'energy_max_voltage_esp32p4':   (HARDWARE.ESP32P4S31,
                                                     '<H',  0x360,       (None, None,                           ('Power',       '"VoltageHigh {}".format($)')) ),
    'energy_min_current_esp32p4':   (HARDWARE.ESP32P4S31,
                                                     '<H',  0x362,       (None, None,                           ('Power',       '"CurrentLow {}".format($)')) ),
    'energy_max_current_esp32p4':   (HARDWARE.ESP32P4S31,
                                                     '<H',  0x364,       (None, None,                           ('Power',       '"CurrentHigh {}".format($)')) ),
    'energy_max_power_limit_esp32p4':
                                    (HARDWARE.ESP32P4S31,
                                                     '<H',  0x366,       (None, None,                           ('Power',       '"MaxPower {}".format($)')) ),
    'energy_max_power_limit_hold_esp32p4':
                                    (HARDWARE.ESP32P4S31,
                                                     '<H',  0x368,       (None, None,                           ('Power',       '"MaxPowerHold {}".format($)')) ),
    'energy_max_power_limit_window_esp32p4':
                                    (HARDWARE.ESP32P4S31,
                                                     '<H',  0x36A,       (None, None,                           ('Power',       '"MaxPowerWindow {}".format($)')) ),
    'energy_max_energy_esp32p4':    (HARDWARE.ESP32P4S31,
                                                     '<H',  0x372,       (None, None,                           ('Power',       '"MaxEnergy {}".format($)')) ),
    'energy_max_energy_start_esp32p4':
                                    (HARDWARE.ESP32P4S31,
                                                     '<H',  0x374,       (None, None,                           ('Power',       '"MaxEnergyStart {}".format($)')) ),
    'mqtt_retry_esp32p4':           (HARDWARE.ESP32P4S31,
                                                     '<H',  0x376,       (None, '10 <= $ <= 32000',             ('MQTT',        '"MqttRetry {}".format($)')) ),
    'poweronstate_esp32p4':         (HARDWARE.ESP32P4S31,
                                                     'B',   0x378,       (None, '0 <= $ <= 5',                  ('Control',     '"PowerOnState {}".format($)')) ),
    'last_module_esp32p4':          (HARDWARE.ESP32P4S31,
                                                     'B',   0x379,       (None, None,                           (INTERNAL,      None)) ),
    'blinktime_esp32p4':            (HARDWARE.ESP32P4S31,
                                                     '<H',  0x37A,       (None, '2 <= $ <= 3600',               ('Control',     '"BlinkTime {}".format($)')) ),
    'blinkcount_esp32p4':           (HARDWARE.ESP32P4S31,
                                                     '<H',  0x37C,       (None, '0 <= $ <= 32000',              ('Control',     '"BlinkCount {}".format($)')) ),
    'light_rotation_esp32p4':       (HARDWARE.ESP32P4S31,
                                                     '<H',  0x37E,       (None, None,                           ('Light',       '"Rotation {}".format($)')) ),
    'flag3_esp32p4':                (HARDWARE.ESP32P4S31,  {
        'user_esp8285_enable_esp32p4':
                                    (HARDWARE.ESP32P4S31,
                                                     '<L', (0x380,1, 1), (None, None,                           ('SetOption',   '"SO51 {}".format($)')) ),
        'time_append_timezone_esp32p4':
                                    (HARDWARE.ESP32P4S31,
                                                     '<L', (0x380,1, 2), (None, None,                           ('SetOption',   '"SO52 {}".format($)')) ),
        'gui_hostname_ip_esp32p4':  (HARDWARE.ESP32P4S31,
                                                     '<L', (0x380,1, 3), (None, None,                           ('SetOption',   '"SO53 {}".format($)')) ),
        'tuya_apply_o20_esp32p4':   (HARDWARE.ESP32P4S31,
                                                     '<L', (0x380,1, 4), (None, None,                           ('SetOption',   '"SO54 {}".format($)')) ),
        'mdns_enabled_esp32p4':     (HARDWARE.ESP32P4S31,
                                                     '<L', (0x380,1, 5), (None, None,                           ('SetOption',   '"SO55 {}".format($)')) ),
        'use_wifi_scan_esp32p4':    (HARDWARE.ESP32P4S31,
                                                     '<L', (0x380,1, 6), (None, None,                           ('SetOption',   '"SO56 {}".format($)')) ),
        'use_wifi_rescan_esp32p4':  (HARDWARE.ESP32P4S31,
                                                     '<L', (0x380,1, 7), (None, None,                           ('SetOption',   '"SO57 {}".format($)')) ),
        'receive_raw_esp32p4':      (HARDWARE.ESP32P4S31,
                                                     '<L', (0x380,1, 8), (None, None,                           ('SetOption',   '"SO58 {}".format($)')) ),
        'hass_tele_on_power_esp32p4':
                                    (HARDWARE.ESP32P4S31,
                                                     '<L', (0x380,1, 9), (None, None,                           ('SetOption',   '"SO59 {}".format($)')) ),
        'sleep_normal_esp32p4':     (HARDWARE.ESP32P4S31,
                                                     '<L', (0x380,1,10), (None, None,                           ('SetOption',   '"SO60 {}".format($)')) ),
        'button_switch_force_local_esp32p4':
                                    (HARDWARE.ESP32P4S31,
                                                     '<L', (0x380,1,11), (None, None,                           ('SetOption',   '"SO61 {}".format($)')) ),
        'no_hold_retain_esp32p4':   (HARDWARE.ESP32P4S31,
                                                     '<L', (0x380,1,12), (None, None,                           ('SetOption',   '"SO62 {}".format($)')) ),
        'no_power_feedback_esp32p4':(HARDWARE.ESP32P4S31,
                                                     '<L', (0x380,1,13), (None, None,                           ('SetOption',   '"SO63 {}".format($)')) ),
        'use_underscore_esp32p4':   (HARDWARE.ESP32P4S31,
                                                     '<L', (0x380,1,14), (None, None,                           ('SetOption',   '"SO64 {}".format($)')) ),
        'fast_power_cycle_disable_esp32p4':
                                    (HARDWARE.ESP32P4S31,
                                                     '<L', (0x380,1,15), (None, None,                           ('SetOption',   '"SO65 {}".format($)')) ),
        'tuya_serial_mqtt_publish_esp32p4':
                                    (HARDWARE.ESP32P4S31,
                                                     '<L', (0x380,1,16), (None, None,                           ('SetOption',   '"SO66 {}".format($)')) ),
        'buzzer_enable_esp32p4':    (HARDWARE.ESP32P4S31,
                                                     '<L', (0x380,1,17), (None, None,                           ('SetOption',   '"SO67 {}".format($)')) ),
        'pwm_multi_channels_esp32p4':
                                    (HARDWARE.ESP32P4S31,
                                                     '<L', (0x380,1,18), (None, None,                           ('SetOption',   '"SO68 {}".format($)')) ),
        'sb_receive_invert_esp32p4':(HARDWARE.ESP32P4S31,
                                                     '<L', (0x380,1,19), (None, None,                           ('SetOption',   '"SO69 {}".format($)')) ),
        'dds2382_model_esp32p4':    (HARDWARE.ESP32P4S31,
                                                     '<L', (0x380,1,21), (None, None,                           ('SetOption',   '"SO71 {}".format($)')) ),
        'hardware_energy_total_esp32p4':
                                    (HARDWARE.ESP32P4S31,
                                                     '<L', (0x380,1,22), (None, None,                           ('SetOption',   '"SO72 {}".format($)')) ),
        'mqtt_buttons_esp32p4':     (HARDWARE.ESP32P4S31,
                                                     '<L', (0x380,1,23), (None, None,                           ('SetOption',   '"SO73 {}".format($)')) ),
        'ds18x20_internal_pullup_esp32p4':
                                    (HARDWARE.ESP32P4S31,
                                                     '<L', (0x380,1,24), (None, None,                           ('SetOption',   '"SO74 {}".format($)')) ),
        'grouptopic_mode_esp32p4':  (HARDWARE.ESP32P4S31,
                                                     '<L', (0x380,1,25), (None, None,                           ('SetOption',   '"SO75 {}".format($)')) ),
        'bootcount_update_esp32p4': (HARDWARE.ESP32P4S31,
                                                     '<L', (0x380,1,26), (None, None,                           ('SetOption',   '"SO76 {}".format($)')) ),
        'slider_dimmer_stay_on_esp32p4':
                                    (HARDWARE.ESP32P4S31,
                                                     '<L', (0x380,1,27), (None, None,                           ('SetOption',   '"SO77 {}".format($)')) ),
        'counter_reset_on_tele_esp32p4':
                                    (HARDWARE.ESP32P4S31,
                                                     '<L', (0x380,1,29), (None, None,                           ('SetOption',   '"SO79 {}".format($)')) ),
        'shutter_mode_esp32p4':     (HARDWARE.ESP32P4S31,
                                                     '<L', (0x380,1,30), (None, None,                           ('SetOption',   '"SO80 {}".format($)')) ),
        'pcf8574_ports_inverted_esp32p4':
                                    (HARDWARE.ESP32P4S31,
                                                     '<L', (0x380,1,31), (None, None,                           ('SetOption',   '"SO81 {}".format($)')) ),
                                    },                      0x380,       (None, None,                           (VIRTUAL,       None)), (None, None) ),
    'energy_kWhdoy_esp32p4':        (HARDWARE.ESP32P4S31,
                                                     '<H',  0x384,       (None, None,                           ('Power',       None)) ),
    'energy_min_power_esp32p4':     (HARDWARE.ESP32P4S31,
                                                     '<H',  0x386,       (None, None,                           ('Power',       '"PowerLow {}".format($)')) ),
    'pn532_password':               (HARDWARE.ESPnP4S31,'<L',  0x3A8,       (None, None,                           ('Sensor',      '"Sensor40 AUTH,{},{}".format($, @["pn532_pack"])')) ),
    'pn532_password_esp32p4':       (HARDWARE.ESP32P4S31,
                                                     '<L',  0x388,       (None, None,                           ('Sensor',      '"Sensor40 AUTH,{},{}".format($, @["pn532_pack"])')) ),
    'module':                       (HARDWARE.ESP ^ (HARDWARE.ESP32S2 | HARDWARE.ESP32S3 | HARDWARE.ESP32P4 | HARDWARE.ESP32S31),
                                                     'B',   0x474,       (None, None,                           ('Management',  '"Module {}".format($)')) ),
    # Mapping 0x38C to 0x496 for ESP32P4 (Domoticz in filesystem)
    'my_gp_esp32':                  (HARDWARE.ESP32 ^   (HARDWARE.ESP32S2 | HARDWARE.ESP32S3 | HARDWARE.ESP32C3 | HARDWARE.ESP32P4 | HARDWARE.ESP32S31 | HARDWARE.ESP32C2 | HARDWARE.ESP32C6 | HARDWARE.ESP32C5 | HARDWARE.ESP32C61),
                                                     '<H',  0x3AC,       ([40], None,                           ('Management',  '"Gpio{} {}".format(#, $)')) ),
    'my_gp_esp32p4':                (HARDWARE.ESP32P4,
                                                     '<H',  0x38C,       ([55], None,                           ('Management',  '"Gpio{} {}".format(#, $)')) ),
    'eth_type':                     (HARDWARE.ESP32 ^ (HARDWARE.ESP32S2 | HARDWARE.ESP32S3 | HARDWARE.ESP32P4 | HARDWARE.ESP32S31),
                                                     'B',   0x446,       (None, '0 <= $ <= 8',                  ('Wifi',        '"EthType {}".format($)')) ),
    'eth_type_esp32p4':             (HARDWARE.ESP32P4,
                                                     'B',   0x3FA,       (None, '0 <= $ <= 8',                  ('Wifi',        '"EthType {}".format($)')) ),
    'eth_clk_mode':                 (HARDWARE.ESP32 ^ (HARDWARE.ESP32S2 | HARDWARE.ESP32S3 | HARDWARE.ESP32P4 | HARDWARE.ESP32S31),
                                                     'B',   0x447,       (None, '0 <= $ <= 3',                  ('Wifi',        '"EthClockMode {}".format($)')) ),
    'eth_clk_mode_esp32p4':         (HARDWARE.ESP32P4,
                                                     'B',   0x3FB,       (None, '0 <= $ <= 3',                  ('Wifi',        '"EthClockMode {}".format($)')) ),
#+  mytmplt       user_template;             // 3FC  2x56 bytes (ESP32-P4)
    'webcam_config':                (HARDWARE.ESP32 ^ (HARDWARE.ESP32S2 | HARDWARE.ESP32S3 | HARDWARE.ESP32P4 | HARDWARE.ESP32S31), {
        'stream':                   (HARDWARE.ESP32 ^ (HARDWARE.ESP32S2 | HARDWARE.ESP32S3 | HARDWARE.ESP32P4 | HARDWARE.ESP32S31),
                                                     '<L', (0x44C,1, 0), (None, None,                           ('Control',     '"WCStream {}".format($)')) ),
        'mirror':                   (HARDWARE.ESP32 ^ (HARDWARE.ESP32S2 | HARDWARE.ESP32S3 | HARDWARE.ESP32P4 | HARDWARE.ESP32S31),
                                                     '<L', (0x44C,1, 1), (None, None,                           ('Control',     '"WCMirror {}".format($)')) ),
        'flip':                     (HARDWARE.ESP32 ^ (HARDWARE.ESP32S2 | HARDWARE.ESP32S3 | HARDWARE.ESP32P4 | HARDWARE.ESP32S31),
                                                     '<L', (0x44C,1, 2), (None, None,                           ('Control',     '"WCFlip {}".format($)')) ),
        'rtsp':                     (HARDWARE.ESP32 ^ (HARDWARE.ESP32S2 | HARDWARE.ESP32S3 | HARDWARE.ESP32P4 | HARDWARE.ESP32S31),
                                                     '<L', (0x44C,1, 3), (None, None,                           ('Control',     '"WCRtsp {}".format($)')) ),
        'awb':                      (HARDWARE.ESP32 ^ (HARDWARE.ESP32S2 | HARDWARE.ESP32S3 | HARDWARE.ESP32P4 | HARDWARE.ESP32S31),
                                                     '<L', (0x44C,1, 4), (None, None,                           ('Control',     '"WCAWB {}".format($)')) ),
        'awb_gain':                 (HARDWARE.ESP32 ^ (HARDWARE.ESP32S2 | HARDWARE.ESP32S3 | HARDWARE.ESP32P4 | HARDWARE.ESP32S31),
                                                     '<L', (0x44C,1, 5), (None, None,                           ('Control',     '"WCAWBGain {}".format($)')) ),
        'aec':                      (HARDWARE.ESP32 ^ (HARDWARE.ESP32S2 | HARDWARE.ESP32S3 | HARDWARE.ESP32P4 | HARDWARE.ESP32S31),
                                                     '<L', (0x44C,1, 6), (None, None,                           ('Control',     '"WCAEC {}".format($)')) ),
        'aec2':                     (HARDWARE.ESP32 ^ (HARDWARE.ESP32S2 | HARDWARE.ESP32S3 | HARDWARE.ESP32P4 | HARDWARE.ESP32S31),
                                                     '<L', (0x44C,1, 7), (None, None,                           ('Control',     '"WCAECDSP {}".format($)')) ),
        'agc':                      (HARDWARE.ESP32 ^ (HARDWARE.ESP32S2 | HARDWARE.ESP32S3 | HARDWARE.ESP32P4 | HARDWARE.ESP32S31),
                                                     '<L', (0x44C,1, 8), (None, None,                           ('Control',     '"WCAGC {}".format($)')) ),
        'raw_gma':                  (HARDWARE.ESP32 ^ (HARDWARE.ESP32S2 | HARDWARE.ESP32S3 | HARDWARE.ESP32P4 | HARDWARE.ESP32S31),
                                                     '<L', (0x44C,1, 9), (None, None,                           ('Control',     '"WCGammaCorrect {}".format($)')) ),
        'lenc':                     (HARDWARE.ESP32 ^ (HARDWARE.ESP32S2 | HARDWARE.ESP32S3 | HARDWARE.ESP32P4 | HARDWARE.ESP32S31),
                                                     '<L', (0x44C,1,10), (None, None,                           ('Control',     '"WCLensCorrect {}".format($)')) ),
        'colorbar':                 (HARDWARE.ESP32 ^ (HARDWARE.ESP32S2 | HARDWARE.ESP32S3 | HARDWARE.ESP32P4 | HARDWARE.ESP32S31),
                                                     '<L', (0x44C,1,11), (None, None,                           ('Control',     '"WCColorbar {}".format($)')) ),
        'wpc':                      (HARDWARE.ESP32 ^ (HARDWARE.ESP32S2 | HARDWARE.ESP32S3 | HARDWARE.ESP32P4 | HARDWARE.ESP32S31),
                                                     '<L', (0x44C,1,12), (None, None,                           ('Control',     '"WCWPC {}".format($)')) ),
        'dcw':                      (HARDWARE.ESP32 ^ (HARDWARE.ESP32S2 | HARDWARE.ESP32S3 | HARDWARE.ESP32P4 | HARDWARE.ESP32S31),
                                                     '<L', (0x44C,1,13), (None, None,                           ('Control',     '"WCDCW {}".format($)')) ),
        'bpc':                      (HARDWARE.ESP32 ^ (HARDWARE.ESP32S2 | HARDWARE.ESP32S3 | HARDWARE.ESP32P4 | HARDWARE.ESP32S31),
                                                     '<L', (0x44C,1,14), (None, None,                           ('Control',     '"WCBPC {}".format($)')) ),
        'feature':                  (HARDWARE.ESP32 ^ (HARDWARE.ESP32S2 | HARDWARE.ESP32S3 | HARDWARE.ESP32P4 | HARDWARE.ESP32S31),
                                                     '<L', (0x44C,2,17), (None, '0 <= $ <= 2',                  ('Control',     '"WCFeature {}".format($)')) ),
        'contrast':                 (HARDWARE.ESP32 ^ (HARDWARE.ESP32S2 | HARDWARE.ESP32S3 | HARDWARE.ESP32P4 | HARDWARE.ESP32S31),
                                                     '<l', (0x44C,3,19), (None, '0 <= $ <= 4',                  ('Control',     '"WCContrast {}".format($-2)')) ),
        'brightness':               (HARDWARE.ESP32 ^ (HARDWARE.ESP32S2 | HARDWARE.ESP32S3 | HARDWARE.ESP32P4 | HARDWARE.ESP32S31),
                                                     '<l', (0x44C,3,22), (None, '0 <= $ <= 4',                  ('Control',     '"WCBrightness {}".format($-2)')) ),
        'saturation':               (HARDWARE.ESP32 ^ (HARDWARE.ESP32S2 | HARDWARE.ESP32S3 | HARDWARE.ESP32P4 | HARDWARE.ESP32S31),
                                                     '<l', (0x44C,3,25), (None, '0 <= $ <= 4',                  ('Control',     '"WCSaturation {}".format($-2)')) ),
        'resolution':               (HARDWARE.ESP32 ^ (HARDWARE.ESP32S2 | HARDWARE.ESP32S3 | HARDWARE.ESP32P4 | HARDWARE.ESP32S31),
                                                     '<l', (0x44C,4,28), (None, '0 <= $ <= 10',                 ('Control',     '"WCResolution {}".format($)')) ),
                                    },                      0x44C,       (None, None,                           (VIRTUAL,       None)), (None, None) ),
    'webcam_config_esp32p4':        (HARDWARE.ESP32P4, {
        'stream':                   (HARDWARE.ESP32P4,
                                                     '<L', (0x46C,1, 0), (None, None,                           ('Control',     '"WCStream {}".format($)')) ),
        'mirror':                   (HARDWARE.ESP32P4,
                                                     '<L', (0x46C,1, 1), (None, None,                           ('Control',     '"WCMirror {}".format($)')) ),
        'flip':                     (HARDWARE.ESP32P4,
                                                     '<L', (0x46C,1, 2), (None, None,                           ('Control',     '"WCFlip {}".format($)')) ),
        'rtsp':                     (HARDWARE.ESP32P4,
                                                     '<L', (0x46C,1, 3), (None, None,                           ('Control',     '"WCRtsp {}".format($)')) ),
        'awb':                      (HARDWARE.ESP32P4,
                                                     '<L', (0x46C,1, 4), (None, None,                           ('Control',     '"WCAWB {}".format($)')) ),
        'awb_gain':                 (HARDWARE.ESP32P4,
                                                     '<L', (0x46C,1, 5), (None, None,                           ('Control',     '"WCAWBGain {}".format($)')) ),
        'aec':                      (HARDWARE.ESP32P4,
                                                     '<L', (0x46C,1, 6), (None, None,                           ('Control',     '"WCAEC {}".format($)')) ),
        'aec2':                     (HARDWARE.ESP32P4,
                                                     '<L', (0x46C,1, 7), (None, None,                           ('Control',     '"WCAECDSP {}".format($)')) ),
        'agc':                      (HARDWARE.ESP32P4,
                                                     '<L', (0x46C,1, 8), (None, None,                           ('Control',     '"WCAGC {}".format($)')) ),
        'raw_gma':                  (HARDWARE.ESP32P4,
                                                     '<L', (0x46C,1, 9), (None, None,                           ('Control',     '"WCGammaCorrect {}".format($)')) ),
        'lenc':                     (HARDWARE.ESP32P4,
                                                     '<L', (0x46C,1,10), (None, None,                           ('Control',     '"WCLensCorrect {}".format($)')) ),
        'colorbar':                 (HARDWARE.ESP32P4,
                                                     '<L', (0x46C,1,11), (None, None,                           ('Control',     '"WCColorbar {}".format($)')) ),
        'wpc':                      (HARDWARE.ESP32P4,
                                                     '<L', (0x46C,1,12), (None, None,                           ('Control',     '"WCWPC {}".format($)')) ),
        'dcw':                      (HARDWARE.ESP32P4,
                                                     '<L', (0x46C,1,13), (None, None,                           ('Control',     '"WCDCW {}".format($)')) ),
        'bpc':                      (HARDWARE.ESP32P4,
                                                     '<L', (0x46C,1,14), (None, None,                           ('Control',     '"WCBPC {}".format($)')) ),
        'contrast':                 (HARDWARE.ESP32P4,
                                                     '<L', (0x46C,3,19), (None, '0 <= $ <= 4',                  ('Control',     '"WCContrast {}".format($-2)')) ),
        'brightness':               (HARDWARE.ESP32P4,
                                                     '<L', (0x46C,3,22), (None, '0 <= $ <= 4',                  ('Control',     '"WCBrightness {}".format($-2)')) ),
        'saturation':               (HARDWARE.ESP32P4,
                                                     '<L', (0x46C,3,25), (None, '0 <= $ <= 4',                  ('Control',     '"WCSaturation {}".format($-2)')) ),
        'resolution':               (HARDWARE.ESP32P4,
                                                     '<L', (0x46C,4,28), (None, '0 <= $ <= 10',                 ('Control',     '"WCResolution {}".format($)')) ),
        'feature':                  (HARDWARE.ESP32P4,
                                                     '<L', (0x46C,2,17), (None, '0 <= $ <= 2',                  ('Control',     '"WCFeature {}".format($)')) ),
                                    },                      0x46C,       (None, None,                           (VIRTUAL,       None)), (None, None) ),
    'eth_address':                  (HARDWARE.ESP32 ^ (HARDWARE.ESP32S2 | HARDWARE.ESP32S3 | HARDWARE.ESP32P4 | HARDWARE.ESP32S31),
                                                     'B',   0x450,       (None, '0 <= $ <= 31',                 ('Wifi',        '"EthAddress {}".format($)')) ),
    'eth_address_esp32p4':          (HARDWARE.ESP32P4,
                                                     'B',   0x470,       (None, '0 <= $ <= 31',                 ('Wifi',        '"EthAddress {}".format($)')) ),

    'module_esp32':                 (HARDWARE.ESP32 ^ (HARDWARE.ESP32S2 | HARDWARE.ESP32S3 | HARDWARE.ESP32P4 | HARDWARE.ESP32S31),
                                                     'B',   0x474,       (None, None,                           ('Management',  '"Module {}".format($+1 & 0xff)')) ),
    'module_esp32p4':               (HARDWARE.ESP32P4,
                                                     'B',   0x471,       (None, None,                           ('Management',  '"Module {}".format($+1 & 0xff)')) ),

    'ws_width':                     (HARDWARE.ESP   ^ (HARDWARE.ESP32S2 | HARDWARE.ESP32S3 | HARDWARE.ESP32P4 | HARDWARE.ESP32S31),
                                                     'B',   0x481,       ([3],  None,                           ('Light',       None)) ),
    'ws_width_esp32p4':             (HARDWARE.ESP32P4,
                                                     'B',   0x472,       ([3],  None,                           ('Light',       None)) ),
    'serial_delimiter':             (HARDWARE.ESP   ^ (HARDWARE.ESP32S2 | HARDWARE.ESP32S3 | HARDWARE.ESP32P4 | HARDWARE.ESP32S31),
                                                     'B',   0x451,       (None, None,                           ('Serial',      '"SerialDelimiter {}".format($)')) ),
    'serial_delimiter_esp32p4':     (HARDWARE.ESP32P4,
                                                     'B',   0x475,       (None, None,                           ('Serial',      '"SerialDelimiter {}".format($)')) ),
    'seriallog_level':              (HARDWARE.ESP   ^ (HARDWARE.ESP32S2 | HARDWARE.ESP32S3 | HARDWARE.ESP32P4 | HARDWARE.ESP32S31),
                                                     'B',   0x452,       (None, '0 <= $ <= 4',                  ('Management',  '"SerialLog {}".format($)')) ),
    'seriallog_level_esp32p4':      (HARDWARE.ESP32P4,
                                                     'B',   0x476,       (None, '0 <= $ <= 4',                  ('Management',  '"SerialLog {}".format($)')) ),
    'sleep':                        (HARDWARE.ESP   ^ (HARDWARE.ESP32S2 | HARDWARE.ESP32S3 | HARDWARE.ESP32P4 | HARDWARE.ESP32S31),
                                                     'B',   0x453,       (None, '0 <= $ <= 250',                ('Management',  '"Sleep {}".format($)')) ),
    'sleep_esp32p4':                (HARDWARE.ESP32P4,
                                                     'B',   0x477,       (None, '0 <= $ <= 250',                ('Management',  '"Sleep {}".format($)')) ),
    'ws_color':                     (HARDWARE.ESP   ^ (HARDWARE.ESP32S2 | HARDWARE.ESP32S3 | HARDWARE.ESP32P4 | HARDWARE.ESP32S31),
                                                     'B',   0x475,       ([4,3],None,                           ('Light',       None)) ),
    'ws_color_esp32p4':             (HARDWARE.ESP32P4,
                                                     'B',   0x478,       ([4,3],None,                           ('Light',       None)) ),
                                    })
SETTING_15_0_1_2['user_template_esp32'] = copy.deepcopy(SETTING_14_6_0_1['user_template_esp32'])
SETTING_15_0_1_2['user_template_esp32'][1].update({
        'gpio':                     (HARDWARE.ESP32 ^ (HARDWARE.ESP32S2 | HARDWARE.ESP32S3 | HARDWARE.ESP32C3 | HARDWARE.ESP32P4 | HARDWARE.ESP32S31 | HARDWARE.ESP32C2 | HARDWARE.ESP32C6 | HARDWARE.ESP32C5 | HARDWARE.ESP32C61),
                                                     '<H',  0x3FC,       ([36], None,                           ('Management',  None)), ('1 if $==65504 else $','65504 if $==1 else $')),
        'gpio_esp32p4':             (HARDWARE.ESP32P4,
                                                     '<H',  0x3FC,       ([55], None,                           ('Management',  None)), ('1 if $==65504 else $','65504 if $==1 else $')),
        'base_esp32p4':             (HARDWARE.ESP32P4,
                                                     'B',   0x71F,       (None, None,                           ('Management',  '"Template {{\\\"NAME\\\":\\\"{}\\\",\\\"GPIO\\\":{},\\\"FLAG\\\":{},\\\"BASE\\\":{}}}".format(@["templatename"],@["user_template_esp32"]["gpio_esp32p4"],@["user_template_esp32"]["flag_esp32p4"],$)')), ('$+1','$-1') ),
        'flag_esp32p4':             (HARDWARE.ESP32P4,
                                                     '<H',  0x3FC+(2*55),(None, None,                           ('Management',  None)) ),
                                    })

# ======================================================================
SETTING_15_0_1_3 = copy.deepcopy(SETTING_15_0_1_2)
SETTING_15_0_1_3.update             ({
    'my_gp_esp32c5':                (HARDWARE.ESP32C5,
                                                     '<H',  0x3AC,       ([29], None,                           ('Management',  '"Gpio{} {}".format(#, $)')) ),
                                    })
SETTING_15_0_1_3['user_template_esp32'][1].update({
        'base_esp32c5':             (HARDWARE.ESP32C5,
                                                     'B',   0x71F,       (None, None,                           ('Management',  '"Template {{\\\"NAME\\\":\\\"{}\\\",\\\"GPIO\\\":{},\\\"FLAG\\\":{},\\\"BASE\\\":{}}}".format(@["templatename"],@["user_template_esp32"]["gpio_esp32c5"],@["user_template_esp32"]["flag_esp32c5"],$)')), ('$+1','$-1') ),
        'gpio_esp32c5':             (HARDWARE.ESP32C5,
                                                     '<H',  0x3FC,       ([29], None,                           ('Management',  None)), ('1 if $==65504 else $','65504 if $==1 else $')),
        'flag_esp32c5':             (HARDWARE.ESP32C5,
                                                     '<H',  0x3FC+(2*29),(None, None,                           ('Management',  None)) ),
                                    })
# ======================================================================
SETTING_15_1_0_1 = copy.deepcopy(SETTING_15_0_1_3)
SETTING_15_1_0_1['flag6'][1].update ({
        'tls_use_ecdsa':            (HARDWARE.ESP,   '<L', (0xF74,1,19), (None, None,                           ('SetOption',   '"SO165 {}".format($)')) ),
                                    })
# ======================================================================
SETTING_15_1_0_3 = copy.deepcopy(SETTING_15_1_0_1)
SETTING_15_1_0_3['sbflag1'][1].update({
        'dali_no_broadcast_slider': (HARDWARE.ESP,   '<L', (0xFA0,1,14), (None, '0 <= $ <= 1',                  ('Light',       '"DaliNoBS {}".format($)')) ),
                                    })
# ======================================================================
SETTING_15_2_0_6 = copy.deepcopy(SETTING_15_1_0_3)
SETTING_15_2_0_6.update             ({
    'i2c_drivers2':                 (HARDWARE.ESP,   '<L',  0xF64,       ([2],  None,                           ('Management',  'list("I2CDriver{} {}".format((#*32)+i+96, 1 if (int($,0) & (1<<i)) else 0) for i in range(0, 32))')),'"0x{:08x}".format($)' ),
                                    })
# ======================================================================
SETTING_15_4_0_1 = copy.deepcopy(SETTING_15_2_0_6)
SETTING_15_4_0_1['webcam_config2'][1].update({
        'resolution':               (HARDWARE.ESP32, '<L', (0x730,1,29), (None, '0 <= $ <= 1',                  ('Control',     None)) ),
                                    })
SETTING_15_4_0_1['webcam_config'][1].update({
        'resolution':               (HARDWARE.ESP32 ^ (HARDWARE.ESP32S2 | HARDWARE.ESP32S3 | HARDWARE.ESP32P4 | HARDWARE.ESP32S31),
                                                     '<l', (0x44C,4,28), (None, '0 <= $ <= 10',                 ('Control',     '"WCResolution {}".format($ | (@["webcam_config2"]["resolution"] << 4))')) ),
                                    })
SETTING_15_4_0_1['webcam_config_esp32s3'][1].update({
        'resolution':               (HARDWARE.ESP32S3,
                                                     '<L', (0x460,4,28), (None, '0 <= $ <= 10',                 ('Control',     '"WCResolution {}".format($ | (@["webcam_config2"]["resolution"] << 4))')) ),
                                    })
SETTING_15_4_0_1['webcam_config_esp32p4'][1].update({
        'resolution':               (HARDWARE.ESP32P4,
                                                     '<L', (0x46C,4,28), (None, '0 <= $ <= 10',                 ('Control',     '"WCResolution {}".format($ | (@["webcam_config2"]["resolution"] << 4))')) ),
                                    })
SETTING_15_4_0_1['webcam_config_esp32s2'][1].update({
        'resolution':               (HARDWARE.ESP32S2,
                                                     '<L', (0x45C,4,28), (None, '0 <= $ <= 10',                 ('Control',     '"WCResolution {}".format($ | (@["webcam_config2"]["resolution"] << 4))')) ),
                                    })
# ======================================================================
SETTING_15_6_0_1 = copy.deepcopy(SETTING_15_4_0_1)
# 0xFBC..0xFCB is a union in Tasmota: depending on the compiled drivers (USE_KEELOQ or USE_TFA_MARBELLA/USE_WIZMOTE/USE_MIEL_HVAC)
# the same 16 bytes are either keeloq_* or marbella_*/wizmote_comm_id/miel_hvac_mb_*. decode-config can not know which driver
# was compiled, so both views are mapped. Both views cover the same bytes: if a restore file contains both and only one of them
# was changed, the value written last (order of keys in the restore file) wins. Edit only one of the two views.
SETTING_15_6_0_1.update             ({
    'marbella_serial':              (HARDWARE.ESP,   '<L',  0xFBC,       (None, None,                           ('Sensor',      None)), '"0x{:08x}".format($)' ),
    'marbella_frequency':           (HARDWARE.ESP,   '<h',  0xFC0,       (None, None,                           ('Sensor',      None)) ),
    'wizmote_comm_id':              (HARDWARE.ESP,   '<L',  0xFC4,       (None, None,                           ('Management',  None)), '"0x{:08x}".format($)' ),
    'miel_hvac_mb_baudrate':        (HARDWARE.ESP,   '<H',  0xFC8,       (None, None,                           ('Serial',      None)), ('$ * 300','$ // 300') ),
    'miel_hvac_mb_address':         (HARDWARE.ESP,   'B',   0xFCA,       (None, '1 <= $ <= 247',                ('Serial',      None)) ),
    'miel_hvac_mb_sconfig':         (HARDWARE.ESP,   'B',   0xFCB,       (None, None,                           ('Serial',      None)) ),
                                    })
SETTING_15_6_0_1['sbflag1'][1].update({
        'miel_hvac_mb_enable':      (HARDWARE.ESP,   '<L', (0xFA0,1,15), (None, '0 <= $ <= 1',                  ('Serial',      '"HVACModbus {}".format($)')) ),
                                    })
# ======================================================================
SETTING_15_6_0_2 = copy.copy(SETTING_15_6_0_1)
SETTING_15_6_0_2.update             ({
    'shutter_options':              (HARDWARE.ESP82, 'B',   0xE78,       ([4],  None,                           ('Shutter',     ('"ShutterInvert{} {}".format(#+1,1 if $ & 1 else 0)',\
                                                                                                                                 '"ShutterLock{} {}".format(#+1,1 if $ & 2 else 0)',\
                                                                                                                                 '"ShutterOpenEndStopTime{} {}".format(#+1,1 if $ & 4 else 0)',\
                                                                                                                                 '"ShutterCloseEndStopTime{} {}".format(#+1,1 if $ & 16 else 0)',\
                                                                                                                                 '"ShutterInvertWebButtons{} {}".format(#+1,1 if $ & 8 else 0)'))) ),
                                    })
# ======================================================================
SETTING_15_6_0_3 = copy.deepcopy(SETTING_15_6_0_2)
SETTING_15_6_0_3.update             ({
    'my_gp_esp32s31':               (HARDWARE.ESP32S31,
                                                     '<H',  0x38C,       ([62], None,                           ('Management',  '"Gpio{} {}".format(#, $)')) ),
    'eth_type_esp32s31':            (HARDWARE.ESP32S31,
                                                     'B',   0x408,       (None, '0 <= $ <= 8',                  ('Wifi',        '"EthType {}".format($)')) ),
    'eth_clk_mode_esp32s31':        (HARDWARE.ESP32S31,
                                                     'B',   0x409,       (None, '0 <= $ <= 3',                  ('Wifi',        '"EthClockMode {}".format($)')) ),
    'webcam_config_esp32s31':       (HARDWARE.ESP32S31, {
        'stream':                   (HARDWARE.ESP32S31,
                                                     '<L', (0x488,1, 0), (None, None,                           ('Control',     '"WCStream {}".format($)')) ),
        'mirror':                   (HARDWARE.ESP32S31,
                                                     '<L', (0x488,1, 1), (None, None,                           ('Control',     '"WCMirror {}".format($)')) ),
        'flip':                     (HARDWARE.ESP32S31,
                                                     '<L', (0x488,1, 2), (None, None,                           ('Control',     '"WCFlip {}".format($)')) ),
        'rtsp':                     (HARDWARE.ESP32S31,
                                                     '<L', (0x488,1, 3), (None, None,                           ('Control',     '"WCRtsp {}".format($)')) ),
        'awb':                      (HARDWARE.ESP32S31,
                                                     '<L', (0x488,1, 4), (None, None,                           ('Control',     '"WCAWB {}".format($)')) ),
        'awb_gain':                 (HARDWARE.ESP32S31,
                                                     '<L', (0x488,1, 5), (None, None,                           ('Control',     '"WCAWBGain {}".format($)')) ),
        'aec':                      (HARDWARE.ESP32S31,
                                                     '<L', (0x488,1, 6), (None, None,                           ('Control',     '"WCAEC {}".format($)')) ),
        'aec2':                     (HARDWARE.ESP32S31,
                                                     '<L', (0x488,1, 7), (None, None,                           ('Control',     '"WCAECDSP {}".format($)')) ),
        'agc':                      (HARDWARE.ESP32S31,
                                                     '<L', (0x488,1, 8), (None, None,                           ('Control',     '"WCAGC {}".format($)')) ),
        'raw_gma':                  (HARDWARE.ESP32S31,
                                                     '<L', (0x488,1, 9), (None, None,                           ('Control',     '"WCGammaCorrect {}".format($)')) ),
        'lenc':                     (HARDWARE.ESP32S31,
                                                     '<L', (0x488,1,10), (None, None,                           ('Control',     '"WCLensCorrect {}".format($)')) ),
        'colorbar':                 (HARDWARE.ESP32S31,
                                                     '<L', (0x488,1,11), (None, None,                           ('Control',     '"WCColorbar {}".format($)')) ),
        'wpc':                      (HARDWARE.ESP32S31,
                                                     '<L', (0x488,1,12), (None, None,                           ('Control',     '"WCWPC {}".format($)')) ),
        'dcw':                      (HARDWARE.ESP32S31,
                                                     '<L', (0x488,1,13), (None, None,                           ('Control',     '"WCDCW {}".format($)')) ),
        'bpc':                      (HARDWARE.ESP32S31,
                                                     '<L', (0x488,1,14), (None, None,                           ('Control',     '"WCBPC {}".format($)')) ),
        'contrast':                 (HARDWARE.ESP32S31,
                                                     '<L', (0x488,3,19), (None, '0 <= $ <= 4',                  ('Control',     '"WCContrast {}".format($-2)')) ),
        'brightness':               (HARDWARE.ESP32S31,
                                                     '<L', (0x488,3,22), (None, '0 <= $ <= 4',                  ('Control',     '"WCBrightness {}".format($-2)')) ),
        'saturation':               (HARDWARE.ESP32S31,
                                                     '<L', (0x488,3,25), (None, '0 <= $ <= 4',                  ('Control',     '"WCSaturation {}".format($-2)')) ),
        'resolution':               (HARDWARE.ESP32S31,
                                                     '<L', (0x488,4,28), (None, '0 <= $ <= 10',                 ('Control',     '"WCResolution {}".format($)')) ),
        'feature':                  (HARDWARE.ESP32S31,
                                                     '<L', (0x488,2,17), (None, '0 <= $ <= 2',                  ('Control',     '"WCFeature {}".format($)')) ),
                                    },                      0x488,       (None, None,                           (VIRTUAL,       None)), (None, None) ),
    'eth_address_esp32s31':         (HARDWARE.ESP32S31,
                                                     'B',   0x48C,       (None, '0 <= $ <= 31',                 ('Wifi',        '"EthAddress {}".format($)')) ),
    'module_esp32s31':              (HARDWARE.ESP32S31,
                                                     'B',   0x48D,       (None, None,                           ('Management',  '"Module {}".format($+1 & 0xff)')) ),
    'ws_width_esp32s31':            (HARDWARE.ESP32S31,
                                                     'B',   0x48E,       ([3],  None,                           ('Light',       None)) ),
    'serial_delimiter_esp32s31':    (HARDWARE.ESP32S31,
                                                     'B',   0x491,       (None, None,                           ('Serial',      '"SerialDelimiter {}".format($)')) ),
    'seriallog_level_esp32s31':     (HARDWARE.ESP32S31,
                                                     'B',   0x492,       (None, '0 <= $ <= 4',                  ('Management',  '"SerialLog {}".format($)')) ),
    'sleep_esp32s31':               (HARDWARE.ESP32S31,
                                                     'B',   0x493,       (None, '0 <= $ <= 250',                ('Management',  '"Sleep {}".format($)')) ),
    'ws_color_esp32s31':            (HARDWARE.ESP32S31,
                                                     'B',   0xEB0,       ([4,3],None,                           ('Light',       None)) ),
    'ldo_mv_esp32s31':              (HARDWARE.ESP32S31,
                                                     '<H',  0x494,       ([1],  None,                           ('Management',  '"Ldo{} {}".format(#+1,$)')) ),
    'ldo_mv_esp32p4':               (HARDWARE.ESP32P4,
                                                     '<H',  0x484,       ([2],  None,                           ('Management',  '"Ldo{} {}".format(#+1,$)')) ),
    'my_gp_esp32c61':               (HARDWARE.ESP32C61,
                                                     '<H',  0x3AC,       ([30], None,                           ('Management',  '"Gpio{} {}".format(#, $)')) ),
                                    })
SETTING_15_6_0_3['user_template_esp32'][1].update({
        'gpio_esp32s31':            (HARDWARE.ESP32S31,
                                                     '<H',  0x40A,       ([62], None,                           ('Management',  None)), ('1 if $==65504 else $','65504 if $==1 else $')),
        'base_esp32s31':            (HARDWARE.ESP32S31,
                                                     'B',   0x71F,       (None, None,                           ('Management',  '"Template {{\\\"NAME\\\":\\\"{}\\\",\\\"GPIO\\\":{},\\\"FLAG\\\":{},\\\"BASE\\\":{}}}".format(@["templatename"],@["user_template_esp32"]["gpio_esp32s31"],@["user_template_esp32"]["flag_esp32s31"],$)')), ('$+1','$-1') ),
        'flag_esp32s31':            (HARDWARE.ESP32S31,
                                                     '<H',  0x40A+(2*62),(None, None,                           ('Management',  None)) ),
        'base_esp32c61':            (HARDWARE.ESP32C61,
                                                     'B',   0x71F,       (None, None,                           ('Management',  '"Template {{\\\"NAME\\\":\\\"{}\\\",\\\"GPIO\\\":{},\\\"FLAG\\\":{},\\\"BASE\\\":{}}}".format(@["templatename"],@["user_template_esp32"]["gpio_esp32c61"],@["user_template_esp32"]["flag_esp32c61"],$)')), ('$+1','$-1') ),
        'gpio_esp32c61':            (HARDWARE.ESP32C61,
                                                     '<H',  0x3FC,       ([30], None,                           ('Management',  None)), ('1 if $==65504 else $','65504 if $==1 else $')),
        'flag_esp32c61':            (HARDWARE.ESP32C61,
                                                     '<H',  0x3FC+(2*30),(None, None,                           ('Management',  None)) ),
                                    })
# ======================================================================
SETTING_16_0_0_2 = copy.copy(SETTING_15_6_0_3)
SETTING_16_0_0_2.update             ({
    'bme680_iaq_baseline':          (HARDWARE.ESP,   '<H',  0xEBC,       ([4],  None,                           ('Sensor',      None)) ),
                                    })
# ======================================================================
SETTING_16_0_0_3 = copy.deepcopy(SETTING_16_0_0_2)
SETTING_16_0_0_3.pop('gpio16_converted',None)
# ======================================================================
SETTING_16_0_0_4 = copy.deepcopy(SETTING_16_0_0_3)
SETTING_16_0_0_4.update             ({
    'location_packed':              (HARDWARE.ESP82, 'B',   0x3D0,       ([12], None,                           ('Timer',       None)) ),
                                    })
SETTING_16_0_0_4['flag6'][1].update ({
        'location_tele':            (HARDWARE.ESP,   '<L', (0xF74,1,20), (None, None,                           ('SetOption',   '"SO166 {}".format($)')) ),
                                    })
# ======================================================================
SETTING_16_0_0_5 = copy.copy(SETTING_16_0_0_4)
SETTING_16_0_0_5.update              ({
    'sensors':                      (HARDWARE.ESP,   '<L',  0x794,       ([2,4],None,                           ('Management',  'list("{}Sensor{} {}".format("Set" if (#[0] < 1) else "Web", (#[1]*32)+i, 1 if (int($,0) & (1<<i)) else 0) for i in range(0, 32))')), '"0x{:08x}".format($)' ),
    'sensors2':                     (HARDWARE.ESP,   '<L',  0x720,       ([2],  None,                           ('Management',  'list("{}Sensor{} {}".format("Set" if (# < 1) else "Web", max(#, 1) * 32 + i + 96 + 1, 1 if (int($,0) & (1<<i)) else 0) for i in range(0, 32))')), '"0x{:08x}".format($)' ),
})
# ======================================================================
SETTING_16_0_0_7 = copy.deepcopy(SETTING_16_0_0_5)
SETTING_16_0_0_7['sbflag1'][1].update({
        'range_extender_no_eth':    (HARDWARE.ESP,   '<L', (0xFA0,1,16), (None, '0 <= $ <= 1',                  ('Wifi',        '"RgxEthernet {}".format($)')) ),
                                    })
# ======================================================================
SETTING_16_1_0_1 = copy.copy(SETTING_16_0_0_7)
