"""Tasmota settings definitions v10 to v12."""

import copy
from decode_config.constants import INTERNAL, SETTINGVAR, VIRTUAL
from decode_config.hardware import HARDWARE
from decode_config.settings.v7_v9 import SETTING_9_5_0_9
# ======================================================================
SETTING_10_0_0_1 = copy.copy(SETTING_9_5_0_9)
SETTING_10_0_0_1.update             ({
    'tcp_config':                   (HARDWARE.ESP,   'B',   0xF5F,       (None, '0 <= $ <= 23',                 ('Serial',      '"TCPConfig {}".format(("5N1","6N1","7N1","8N1","5N2","6N2","7N2","8N2","5E1","6E1","7E1","8E1","5E2","6E2","7E2","8E2","5O1","6O1","7O1","8O1","5O2","6O2","7O2","8O2")[$ % 24])')) ),
    'shutter_tilt_config':          (HARDWARE.ESP,   'b',   0x508,       ([5,4],None,                           ('Shutter',     'list("ShutterTiltConfig{} {}".format(k+1, list(",".join(str(@["shutter_tilt_config"][i][j]) for i in range(0, len(@["shutter_tilt_config"]))) for j in range(0, len(@["shutter_tilt_config"][0])))[k]) for k in range(0,len(@["shutter_tilt_config"][0])))')) ),
    'shutter_tilt_pos':             (HARDWARE.ESP,   'b',   0x51C,       ([4],  None,                           ('Shutter',     None)) ),
                                    })
# ======================================================================
SETTING_10_0_0_3 = copy.deepcopy(SETTING_10_0_0_1)
SETTING_10_0_0_3.update             ({
    'light_step_pixels':            (HARDWARE.ESP,   'B',   0xF60,       (None, None,                           ('Light',       '"StepPixels {}".format($)')) ),
    'influxdb_period':              (HARDWARE.ESP,   '<H',  0x520,       (None, '0 <= $ <= 3600',               ('Management',  '"IfxPeriod {}".format($)')) ),
                                    })
SETTING_10_0_0_3['flag5'][1].update ({
        'tuya_allow_dimmer_0':      (HARDWARE.ESP,   '<L', (0xFB4,1,17), (None, None,                           ('SetOption',   '"SO131 {}".format($)')) ),
                                    })
# ======================================================================
SETTING_10_0_0_4 = copy.deepcopy(SETTING_10_0_0_3)
SETTING_10_0_0_4.update             ({
    'shift595_device_count':        (HARDWARE.ESP,   'B',   0xEC6,       (None, None,                           ('Sensor',      '"Shift595DeviceCount {}".format($)')) ),
                                    })
SETTING_10_0_0_4['sbflag1'][1].update({
        'sspm_display':             (HARDWARE.ESP32, '<L', (0xFA0,1,8),  (None, '0 <= $ <= 1',                  ('Management',  '"SSPMDisplay {}".format($)')) ),
                                    })
SETTING_10_0_0_4['flag5'][1].update ({
        'tls_use_fingerprint':      (HARDWARE.ESP,   '<L', (0xFB4,1,18), (None, None,                           ('SetOption',   '"SO132 {}".format($)')) ),
        'shift595_invert_outputs':  (HARDWARE.ESP,   '<L', (0xFB4,1,19), (None, None,                           ('SetOption',   '"SO133 {}".format($)')) ),
                                    })
# ======================================================================
SETTING_10_1_0_3 = copy.copy(SETTING_10_0_0_4)
SETTING_10_1_0_3.update             ({
    'sserial_config':               (HARDWARE.ESP,   'B',   0x33E,       (None, None,                           ('Serial',      '"SSerialConfig {}".format(("5N1","6N1","7N1","8N1","5N2","6N2","7N2","8N2","5E1","6E1","7E1","8E1","5E2","6E2","7E2","8E2","5O1","6O1","7O1","8O1","5O2","6O2","7O2","8O2")[$ % 24])')) ),
                                    })
# ======================================================================
SETTING_10_1_0_5 = copy.deepcopy(SETTING_10_1_0_3)
SETTING_10_1_0_5.update             ({
    'eth_ipv4_address':             (HARDWARE.ESP32, '<L',  0xF88,       ([5], None,                            ('Wifi',        'list("{} {}".format(["EthIPAddress","EthGateway","EthSubnetmask","EthDNSServer","EthDNSServer2"][i], socket.inet_ntoa(struct.pack("<L", @["eth_ipv4_address"][i]))) for i in range(0, len(@["eth_ipv4_address"])))')), ("socket.inet_ntoa(struct.pack('<L', $))", "struct.unpack('<L', socket.inet_aton($))[0]") ),
                                    })
# ======================================================================
SETTING_10_1_0_6 = copy.deepcopy(SETTING_10_1_0_5)
SETTING_10_1_0_6.update             ({
    'web_time_start':               (HARDWARE.ESP,   'B',   0x33C,       (None, None,                           ('Management',  '"WebTime {},{}".format($,@["web_time_end"])')) ),
    'web_time_end':                 (HARDWARE.ESP,   'B',   0x33D,       (None, None,                           ('Management',  None)) ),
    'pwm_value_ext':                (HARDWARE.ESP32, '<H',  0x560,       ([11], '0 <= $ <= 1023',               ('Management',  '"Pwm{} {}".format(#+1+5,$)')) ),
    'eth_type':                     (HARDWARE.ESP32 ^ (HARDWARE.ESP32S2 | HARDWARE.ESP32S3),
                                                     'B',   0x446,       (None, '0 <= $ <= 8',                  ('Wifi',        '"EthType {}".format($)')) ),
    'eth_type_esp32s3':             (HARDWARE.ESP32S3,
                                                     'B',   0x40E,       (None, '0 <= $ <= 8',                  ('Wifi',        '"EthType {}".format($)')) ),
    'eth_clk_mode':                 (HARDWARE.ESP32 ^ (HARDWARE.ESP32S2 | HARDWARE.ESP32S3),
                                                     'B',   0x447,       (None, '0 <= $ <= 3',                  ('Wifi',        '"EthClockMode {}".format($)')) ),
    'eth_clk_mode_esp32s3':         (HARDWARE.ESP32S3,
                                                     'B',   0x40F,       (None, '0 <= $ <= 3',                  ('Wifi',        '"EthClockMode {}".format($)')) ),
    'eth_address':                  (HARDWARE.ESP32 ^ (HARDWARE.ESP32S2 | HARDWARE.ESP32S3),
                                                     'B',   0x450,       (None, '0 <= $ <= 31',                 ('Wifi',        '"EthAddress {}".format($)')) ),
    'eth_address_esp32s3':          (HARDWARE.ESP32S3,
                                                     'B',   0x45E,       (None, '0 <= $ <= 31',                 ('Wifi',        '"EthAddress {}".format($)')) ),
    'module_esp32':                 (HARDWARE.ESP32 ^ (HARDWARE.ESP32S2 | HARDWARE.ESP32S3),
                                                     'B',   0x474,       (None, None,                           ('Management',  '"Module {}".format($+1 & 0xff)')) ),
    'module_esp32s3':               (HARDWARE.ESP32S3,
                                                     'B',   0x45F,       (None, None,                           ('Management',  '"Module {}".format($+1 & 0xff)')) ),
    'webcam_config':                (HARDWARE.ESP32 ^ (HARDWARE.ESP32S2 | HARDWARE.ESP32S3), {
        'stream':                   (HARDWARE.ESP32 ^ (HARDWARE.ESP32S2 | HARDWARE.ESP32S3),
                                                     '<L', (0x44C,1, 0), (None, None,                           ('Control',     '"WCStream {}".format($)')) ),
        'mirror':                   (HARDWARE.ESP32 ^ (HARDWARE.ESP32S2 | HARDWARE.ESP32S3),
                                                     '<L', (0x44C,1, 1), (None, None,                           ('Control',     '"WCMirror {}".format($)')) ),
        'flip':                     (HARDWARE.ESP32 ^ (HARDWARE.ESP32S2 | HARDWARE.ESP32S3),
                                                     '<L', (0x44C,1, 2), (None, None,                           ('Control',     '"WCFlip {}".format($)')) ),
        'rtsp':                     (HARDWARE.ESP32 ^ (HARDWARE.ESP32S2 | HARDWARE.ESP32S3),
                                                     '<L', (0x44C,1, 3), (None, None,                           ('Control',     '"WCRtsp {}".format($)')) ),
        'contrast':                 (HARDWARE.ESP32 ^ (HARDWARE.ESP32S2 | HARDWARE.ESP32S3),
                                                     '<l', (0x44C,3,19), (None, '0 <= $ <= 4',                  ('Control',     '"WCContrast {}".format($-2)')) ),
        'brightness':               (HARDWARE.ESP32 ^ (HARDWARE.ESP32S2 | HARDWARE.ESP32S3),
                                                     '<l', (0x44C,3,22), (None, '0 <= $ <= 4',                  ('Control',     '"WCBrightness {}".format($-2)')) ),
        'saturation':               (HARDWARE.ESP32 ^ (HARDWARE.ESP32S2 | HARDWARE.ESP32S3),
                                                     '<l', (0x44C,3,25), (None, '0 <= $ <= 4',                  ('Control',     '"WCSaturation {}".format($-2)')) ),
        'resolution':               (HARDWARE.ESP32 ^ (HARDWARE.ESP32S2 | HARDWARE.ESP32S3),
                                                     '<l', (0x44C,4,28), (None, '0 <= $ <= 10',                 ('Control',     '"WCResolution {}".format($)')) ),
                                    },                      0x44C,       (None, None,                           (VIRTUAL,       None)), (None, None) ),
    'webcam_config_esp32s3':        (HARDWARE.ESP32S3, {
        'stream':                   (HARDWARE.ESP32S3,
                                                     '<L', (0x460,1, 0), (None, None,                           ('Control',     '"WCStream {}".format($)')) ),
        'mirror':                   (HARDWARE.ESP32S3,
                                                     '<L', (0x460,1, 1), (None, None,                           ('Control',     '"WCMirror {}".format($)')) ),
        'flip':                     (HARDWARE.ESP32S3,
                                                     '<L', (0x460,1, 2), (None, None,                           ('Control',     '"WCFlip {}".format($)')) ),
        'rtsp':                     (HARDWARE.ESP32S3,
                                                     '<L', (0x460,1, 3), (None, None,                           ('Control',     '"WCRtsp {}".format($)')) ),
        'contrast':                 (HARDWARE.ESP32S3,
                                                     '<L', (0x460,3,19), (None, '0 <= $ <= 4',                  ('Control',     '"WCContrast {}".format($-2)')) ),
        'brightness':               (HARDWARE.ESP32S3,
                                                     '<L', (0x460,3,22), (None, '0 <= $ <= 4',                  ('Control',     '"WCBrightness {}".format($-2)')) ),
        'saturation':               (HARDWARE.ESP32S3,
                                                     '<L', (0x460,3,25), (None, '0 <= $ <= 4',                  ('Control',     '"WCSaturation {}".format($-2)')) ),
        'resolution':               (HARDWARE.ESP32S3,
                                                     '<L', (0x460,4,28), (None, '0 <= $ <= 10',                 ('Control',     '"WCResolution {}".format($)')) ),
                                    },                      0x460,       (None, None,                           (VIRTUAL,       None)), (None, None) ),
    'webcam_config_esp32s2':        (HARDWARE.ESP32S2, {
        'stream':                   (HARDWARE.ESP32S2,
                                                     '<L', (0x45C,1, 0), (None, None,                           ('Control',     '"WCStream {}".format($)')) ),
        'mirror':                   (HARDWARE.ESP32S2,
                                                     '<L', (0x45C,1, 1), (None, None,                           ('Control',     '"WCMirror {}".format($)')) ),
        'flip':                     (HARDWARE.ESP32S2,
                                                     '<L', (0x45C,1, 2), (None, None,                           ('Control',     '"WCFlip {}".format($)')) ),
        'rtsp':                     (HARDWARE.ESP32S2,
                                                     '<L', (0x45C,1, 3), (None, None,                           ('Control',     '"WCRtsp {}".format($)')) ),
        'contrast':                 (HARDWARE.ESP32S2,
                                                     '<L', (0x45C,3,19), (None, '0 <= $ <= 4',                  ('Control',     '"WCContrast {}".format($-2)')) ),
        'brightness':               (HARDWARE.ESP32S2,
                                                     '<L', (0x45C,3,22), (None, '0 <= $ <= 4',                  ('Control',     '"WCBrightness {}".format($-2)')) ),
        'saturation':               (HARDWARE.ESP32S2,
                                                     '<L', (0x45C,3,25), (None, '0 <= $ <= 4',                  ('Control',     '"WCSaturation {}".format($-2)')) ),
        'resolution':               (HARDWARE.ESP32S2,
                                                     '<L', (0x45C,4,28), (None, '0 <= $ <= 10',                 ('Control',     '"WCResolution {}".format($)')) ),
                                    },                      0x45C,       (None, None,                           (VIRTUAL,       None)), (None, None) ),
    'ws_width':                     (HARDWARE.ESP ^ (HARDWARE.ESP32S2 | HARDWARE.ESP32S3),
                                                     'B',   0x481,       ([3],  None,                           ('Light',       None)) ),
    'ws_width_esp32s3':             (HARDWARE.ESP32S3,
                                                     'B',   0x464,       ([3],  None,                           ('Light',       None)) ),
    'serial_delimiter':             (HARDWARE.ESP ^ (HARDWARE.ESP32S2 | HARDWARE.ESP32S3),
                                                     'B',   0x451,       (None, None,                           ('Serial',      '"SerialDelimiter {}".format($)')) ),
    'serial_delimiter_esp32s3':     (HARDWARE.ESP32S3,
                                                     'B',   0x467,       (None, None,                           ('Serial',      '"SerialDelimiter {}".format($)')) ),
    'seriallog_level':              (HARDWARE.ESP ^ (HARDWARE.ESP32S2 | HARDWARE.ESP32S3),
                                                     'B',   0x452,       (None, '0 <= $ <= 4',                  ('Management',  '"SerialLog {}".format($)')) ),
    'seriallog_level_esp32s3':      (HARDWARE.ESP32S3,
                                                     'B',   0x468,       (None, '0 <= $ <= 4',                  ('Management',  '"SerialLog {}".format($)')) ),
    'sleep':                        (HARDWARE.ESP ^ (HARDWARE.ESP32S2 | HARDWARE.ESP32S3),
                                                     'B',   0x453,       (None, '0 <= $ <= 250',                ('Management',  '"Sleep {}".format($)')) ),
    'sleep_esp32s3':                (HARDWARE.ESP32S3,
                                                     'B',   0x469,       (None, '0 <= $ <= 250',                ('Management',  '"Sleep {}".format($)')) ),
    'domoticz_switch_idx':          (HARDWARE.ESP ^ (HARDWARE.ESP32S2 | HARDWARE.ESP32S3),
                                                     '<H',  0x454,       ([4],  None,                           ('Domoticz',    '"DzSwitchIdx{} {}".format(#+1,$)')) ),
    'domoticz_switch_idx_esp32s3':  (HARDWARE.ESP32S3,
                                                     '<H',  0x46A,       ([4],  None,                           ('Domoticz',    '"DzSwitchIdx{} {}".format(#+1,$)')) ),
    'domoticz_sensor_idx':          (HARDWARE.ESP ^ (HARDWARE.ESP32S2 | HARDWARE.ESP32S3),
                                                     '<H',  0x45C,       ([12], None,                           ('Domoticz',    '"DzSensorIdx{} {}".format(#+1,$)')) ),
    'domoticz_sensor_idx_esp32s3':  (HARDWARE.ESP32S3,
                                                     '<H',  0x472,       ([12], None,                           ('Domoticz',    '"DzSensorIdx{} {}".format(#+1,$)')) ),
    'ws_color':                     (HARDWARE.ESP ^ (HARDWARE.ESP32S2 | HARDWARE.ESP32S3),
                                                     'B',   0x475,       ([4,3],None,                           ('Light',       None)) ),
    'ws_color_esp32s3':             (HARDWARE.ESP32S3,
                                                     'B',   0x48A,       ([4,3],None,                           ('Light',       None)) ),
    'my_gp_esp32':                  (HARDWARE.ESP32 ^ (HARDWARE.ESP32S2 | HARDWARE.ESP32S3 | HARDWARE.ESP32C3 | HARDWARE.ESP32C2 | HARDWARE.ESP32C6),
                                                     '<H',  0x3AC,       ([40], None,                           ('Management',  '"Gpio{} {}".format(#, $)')) ),
    'eth_type_esp32s2':             (HARDWARE.ESP32S2,
                                                     'B',   0x454,       (None, '0 <= $ <= 8',                  ('Wifi',        '"EthType {}".format($)')) ),
    'eth_clk_mode_esp32s2':         (HARDWARE.ESP32S2,
                                                     'B',   0x455,       (None, '0 <= $ <= 3',                  ('Wifi',        '"EthClockMode {}".format($)')) ),
    'eth_address_esp32s2':          (HARDWARE.ESP32S2,
                                                     'B',   0x460,       (None, '0 <= $ <= 31',                 ('Wifi',        '"EthAddress {}".format($)')) ),
    'module_esp32s2':               (HARDWARE.ESP32S2,
                                                     'B',   0x484,       (None, None,                           ('Management',  '"Module {}".format($+1 & 0xff)')) ),
    'ws_width_esp32s2':             (HARDWARE.ESP32S2,
                                                     'B',   0x491,       ([3],  None,                           ('Light',       None)) ),
    'serial_delimiter_esp32s2':     (HARDWARE.ESP32S2,
                                                     'B',   0x461,       (None, None,                           ('Serial',      '"SerialDelimiter {}".format($)')) ),
    'seriallog_level_esp32s2':      (HARDWARE.ESP32S2,
                                                     'B',   0x462,       (None, '0 <= $ <= 4',                  ('Management',  '"SerialLog {}".format($)')) ),
    'sleep_esp32s2':                (HARDWARE.ESP32S2,
                                                     'B',   0x463,       (None, '0 <= $ <= 250',                ('Management',  '"Sleep {}".format($)')) ),
    'domoticz_switch_idx_esp32s2':  (HARDWARE.ESP32S2,
                                                     '<H',  0x464,       ([4],  None,                           ('Domoticz',    '"DzSwitchIdx{} {}".format(#+1,$)')) ),
    'domoticz_sensor_idx_esp32s2':  (HARDWARE.ESP32S2,
                                                     '<H',  0x46C,       ([12], None,                           ('Domoticz',    '"DzSensorIdx{} {}".format(#+1,$)')) ),
    'ws_color_esp32s2':             (HARDWARE.ESP32S2,
                                                     'B',   0x485,       ([4,3],None,                           ('Light',       None)) ),
    'my_gp_esp32c3':                (HARDWARE.ESP32C3,
                                                     '<H',  0x3AC,       ([22], None,                           ('Management',  '"Gpio{} {}".format(#, $)')) ),
    'my_gp_esp32s2':                (HARDWARE.ESP32S2,
                                                     '<H',  0x3AC,       ([47], None,                           ('Management',  '"Gpio{} {}".format(#, $)')) ),
    'my_gp_esp32s3':                (HARDWARE.ESP32S3,
                                                     '<H',  0x3AC,       ([49], None,                           ('Management',  '"Gpio{} {}".format(#, $)')) ),
                                    })
SETTING_10_1_0_6['user_template_esp32'][1].update({
        'base':                     (HARDWARE.ESP32 ^ (HARDWARE.ESP32S2 | HARDWARE.ESP32S3 | HARDWARE.ESP32C3 | HARDWARE.ESP32P4 | HARDWARE.ESP32S31 | HARDWARE.ESP32C2 | HARDWARE.ESP32C6 | HARDWARE.ESP32C5 | HARDWARE.ESP32C61),
                                                     'B',   0x71F,       (None, None,                           ('Management',  '"Template {{\\\"NAME\\\":\\\"{}\\\",\\\"GPIO\\\":{},\\\"FLAG\\\":{},\\\"BASE\\\":{}}}".format(@["templatename"],@["user_template_esp32"]["gpio"],@["user_template_esp32"]["flag"],$)')), ('$+1','$-1') ),
        'gpio':                     (HARDWARE.ESP32 ^ (HARDWARE.ESP32S2 | HARDWARE.ESP32S3 | HARDWARE.ESP32C3),
                                                     '<H',  0x3FC,       ([36], None,                           ('Management',  None)), ('1 if $==65504 else $','65504 if $==1 else $')),
        'flag':                     (HARDWARE.ESP32 ^ (HARDWARE.ESP32S2 | HARDWARE.ESP32S3 | HARDWARE.ESP32C3 | HARDWARE.ESP32P4 | HARDWARE.ESP32S31 | HARDWARE.ESP32C2 | HARDWARE.ESP32C6 | HARDWARE.ESP32C5 | HARDWARE.ESP32C61),
                                                     '<H',  0x3FC+(2*36),(None, None,                           ('Management',  None)) ),
        'base_esp32c3':             (HARDWARE.ESP32C3,
                                                     'B',   0x71F,       (None, None,                           ('Management',  '"Template {{\\\"NAME\\\":\\\"{}\\\",\\\"GPIO\\\":{},\\\"FLAG\\\":{},\\\"BASE\\\":{}}}".format(@["templatename"],@["user_template_esp32"]["gpio_esp32c3"],@["user_template_esp32"]["flag_esp32c3"],$)')), ('$+1','$-1') ),
        'gpio_esp32c3':             (HARDWARE.ESP32C3,
                                                     '<H',  0x3FC,       ([22], None,                           ('Management',  None)), ('1 if $==65504 else $','65504 if $==1 else $')),
        'flag_esp32c3':             (HARDWARE.ESP32C3,
                                                     '<H',  0x3FC+(2*22),(None, None,                           ('Management',  None)) ),
        'base_esp32s2':             (HARDWARE.ESP32S2,
                                                     'B',   0x71F,       (None, None,                           ('Management',  '"Template {{\\\"NAME\\\":\\\"{}\\\",\\\"GPIO\\\":{},\\\"FLAG\\\":{},\\\"BASE\\\":{}}}".format(@["templatename"],@["user_template_esp32"]["gpio_esp32s2"],@["user_template_esp32"]["flag_esp32s2"],$)')), ('$+1','$-1') ),
        'gpio_esp32s2':             (HARDWARE.ESP32S2,
                                                     '<H',  0x40A,       ([36], None,                           ('Management',  None)), ('1 if $==65504 else $','65504 if $==1 else $')),
        'flag_esp32s2':             (HARDWARE.ESP32S2,
                                                     '<H',  0x40A+(2*36),(None, None,                           ('Management',  None)) ),
        'base_esp32s3':             (HARDWARE.ESP32S3,
                                                     'B',   0x71F,       (None, None,                           ('Management',  '"Template {{\\\"NAME\\\":\\\"{}\\\",\\\"GPIO\\\":{},\\\"FLAG\\\":{},\\\"BASE\\\":{}}}".format(@["templatename"],@["user_template_esp32"]["gpio_esp32s3"],@["user_template_esp32"]["flag_esp32s3"],$)')), ('$+1','$-1') ),
        'gpio_esp32s3':             (HARDWARE.ESP32S3,
                                                     '<H',  0x410,       ([38], None,                           ('Management',  None)), ('1 if $==65504 else $','65504 if $==1 else $')),
        'flag_esp32s3':             (HARDWARE.ESP32S3,
                                                     '<H',  0x410+(2*38),(None, None,                           ('Management',  None)) ),
                                    })
SETTING_10_1_0_6['flag5'][1].update ({
        'pwm_force_same_phase':     (HARDWARE.ESP,   '<L', (0xFB4,1,20), (None, None,                           ('SetOption',   '"SO134 {}".format($)')) ),
                                    })
# ======================================================================
SETTING_11_0_0_3 = copy.deepcopy(SETTING_10_1_0_6)
SETTING_11_0_0_3.update             ({
    'pulse_timer':                  (HARDWARE.ESP,   '<H',  0x57C,       ([32], '0 <= $ <= 65535',              ('Control',     '"PulseTime{} {}".format(#+1,$)')) ),
    'rf_duplicate_time':            (HARDWARE.ESP,   '<H',  0x522,       (None, '10 <= $ <= 65535',             ('Rf',          '"RfTimeOut {}".format($)')) ),
                                    })
SETTING_11_0_0_3['flag5'][1].update ({
        'display_no_splash':        (HARDWARE.ESP,   '<L', (0xFB4,1,21), (None, None,                           ('SetOption',   '"SO135 {}".format($)')) ),
                                    })
# ======================================================================
SETTING_11_0_0_4 = copy.deepcopy(SETTING_11_0_0_3)
SETTING_11_0_0_4['sbflag1'][1].update({
        'local_ntp_server':         (HARDWARE.ESP32, '<L', (0xFA0,1,9),  (None, '0 <= $ <= 1',                  ('Management',  '"RtcNtpserver {}".format($)')) ),
                                    })
SETTING_11_0_0_4.update             ({
    'ds3502_state':                 (HARDWARE.ESP,   'B',  0x4CA,       ([4], '0 <= $ <= 127',                  ('Sensor',      '"Wiper{} {}".format(#+1,$)')) ),
                                    })
SETTING_11_0_0_4['flag5'][1].update ({
        'tuyasns_no_immediate':     (HARDWARE.ESP,   '<L', (0xFB4,1,22), (None, None,                           ('SetOption',   '"SO136 {}".format($)')) ),
        'tuya_exclude_heartbeat':   (HARDWARE.ESP,   '<L', (0xFB4,1,23), (None, None,                           ('SetOption',   '"SO137 {}".format($)')) ),
                                    })
# ======================================================================
SETTING_11_0_0_5 = copy.deepcopy(SETTING_11_0_0_4)
SETTING_11_0_0_5.update             ({
    'weight_absconv_a':             (HARDWARE.ESP,   '<l',  0x524,       (None, None,                           ('Sensor',      None)) ),
    'weight_absconv_b':             (HARDWARE.ESP,   '<l',  0x528,       (None, None,                           ('Sensor',      None)) ),
                                    })
SETTING_11_0_0_5['sbflag1'][1].update({
        'influxdb_sensor':          (HARDWARE.ESP,   '<L', (0xFA0,1,10),  (None, '0 <= $ <= 1',                 ('Management',  '"IfxSensor {}".format($)')) ),
                                    })
SETTING_11_0_0_5['flag5'][1].pop('tuya_exclude_heartbeat',None)
SETTING_11_0_0_5['flag5'][1].update ({
        'tuya_exclude_from_mqtt':   (HARDWARE.ESP,   '<L', (0xFB4,1,23), (None, None,                           ('SetOption',   '"SO137 {}".format($)')) ),
                                    })
# ======================================================================
SETTING_11_0_0_6 = copy.deepcopy(SETTING_11_0_0_5)
SETTING_11_0_0_6.update             ({
    'weight_absconv_a':             (HARDWARE.ESP,   '<l',  0x524,       (None, None,                           ('Sensor',      '"Sensor34 10 {}".format($)')) ),
    'weight_absconv_b':             (HARDWARE.ESP,   '<l',  0x528,       (None, None,                           ('Sensor',      '"Sensor34 11 {}".format($)')) ),
                                    })
# ======================================================================
SETTING_11_0_0_7 = copy.deepcopy(SETTING_11_0_0_6)
SETTING_11_0_0_7.update             ({
    'weight_offset':                (HARDWARE.ESP,   '<l',  0x578,       (None, None,                           ('Sensor',      None)) ),
    'weight_user_tare':             (HARDWARE.ESP,   '<l',  0x338,       (None, None,                           ('Sensor',      '"Sensor34 10 {}".format($)')) ),
    'weight_absconv_a':             (HARDWARE.ESP,   '<l',  0x524,       (None, None,                           ('Sensor',      '"Sensor34 11 {}".format($)')) ),
    'weight_absconv_b':             (HARDWARE.ESP,   '<l',  0x528,       (None, None,                           ('Sensor',      '"Sensor34 12 {}".format($)')) ),
                                    })
SETTING_11_0_0_7['flag5'][1].update ({
        'gui_table_align':          (HARDWARE.ESP,   '<L', (0xFB4,1,24), (None, None,                           ('SetOption',   '"SO138 {}".format($)')) ),
                                    })
# ======================================================================
SETTING_11_1_0_1 = copy.deepcopy(SETTING_11_0_0_7)
SETTING_11_1_0_1[SETTINGVAR][HARDWARE.hstr(HARDWARE.ESP)].pop()    # SET_MAX
SETTING_11_1_0_1[SETTINGVAR][HARDWARE.hstr(HARDWARE.ESP32)].pop()  # SET_MAX
SETTING_11_1_0_1[SETTINGVAR][HARDWARE.hstr(HARDWARE.ESP82)].pop()  # SET_MAX
SETTING_11_1_0_1[SETTINGVAR][HARDWARE.hstr(HARDWARE.ESP)].extend(['SET_INFLUXDB_RP'])
SETTING_11_1_0_1[SETTINGVAR][HARDWARE.hstr(HARDWARE.ESP82)].extend(['SET_INFLUXDB_RP'])
SETTING_11_1_0_1[SETTINGVAR][HARDWARE.hstr(HARDWARE.ESP32)].extend(['SET_INFLUXDB_RP'])
SETTING_11_1_0_1[SETTINGVAR][HARDWARE.hstr(HARDWARE.ESP)].extend(['SET_MAX'])
SETTING_11_1_0_1[SETTINGVAR][HARDWARE.hstr(HARDWARE.ESP82)].extend(['SET_MAX'])
SETTING_11_1_0_1[SETTINGVAR][HARDWARE.hstr(HARDWARE.ESP32)].extend(['SET_MAX'])
SETTING_11_1_0_1.update             ({
    'influxdb_rp':                  (HARDWARE.ESP82, '699s',(0x017,'SET_INFLUXDB_RP'),
                                                                         (None,  None,                          ('Management',  '"IfxRP {}".format("\\"" if len($) == 0 else $$)')) ),
    'influxdb_rp32':                (HARDWARE.ESP32, '699s',(0x017,'SET_INFLUXDB_RP'),
                                                                         (None,  None,                          ('Management',  '"IfxRP {}".format("\\"" if len($) == 0 else $)')) ),
                                    })

SETTING_11_1_0_1.update             ({
    'energy_kWhexport_ph':          (HARDWARE.ESP,   '<l',  0xF7C,       ([3], '0 <= $ <= 4294967295',          ('Power',       '"EnergyExportActive{} {}".format(#+1,int(round(float($)//100)))')) ),
    'flowratemeter_calibration':    (HARDWARE.ESP,   '<H',  0xF78,       ([2], None,                            ('Sensor',      '"Sensor96 {} {}".format(#+1,$)'))),
                                    })
SETTING_11_1_0_1['flag5'][1].update ({
        'mm_vs_inch':               (HARDWARE.ESP,   '<L', (0xFB4,1,25), (None, None,                           ('SetOption',   '"SO139 {}".format($)')) ),
                                    })
SETTING_11_1_0_1['SensorBits1'][1].update ({
        'flowratemeter_unit':       (HARDWARE.ESP,   'B',  (0x717,1, 1), (None, '0 <= $ <= 1',                  ('Sensor',      '"Sensor96 0 {}".format($)')) ),
                                    })
# ======================================================================
SETTING_11_1_0_2 = copy.deepcopy(SETTING_11_1_0_1)
SETTING_11_1_0_2.update             ({
    'webcam_config2':               (HARDWARE.ESP32, {
        'wb_mode':                  (HARDWARE.ESP32, '<L', (0x730,3, 0), (None, '0 <= $ <= 6',                  ('Control',     '"WCWBMode {}".format($)')) ),
        'ae_level':                 (HARDWARE.ESP32, '<L', (0x730,3, 3), (None, '-2 <= $ <= 2',                 ('Control',     '"WCAELevel {}".format($)')), ('$ - 2','$ + 2') ),
        'aec_value':                (HARDWARE.ESP32, '<L', (0x730,11,6), (None, '0 <= $ <= 1200',               ('Control',     '"WCAECValue {}".format($)')) ),
        'gainceiling':              (HARDWARE.ESP32, '<L', (0x730,3,17), (None, '0 <= $ <= 6',                  ('Control',     '"WCGainCeiling {}".format($)')) ),
        'agc_gain':                 (HARDWARE.ESP32, '<L', (0x730,5,20), (None, '0 <= $ <= 30',                 ('Control',     '"WCAGCGain {}".format($)')) ),
        'special_effect':           (HARDWARE.ESP32, '<L', (0x730,3,25), (None, '0 <= $ <= 6',                  ('Control',     '"WCSpecialEffect {}".format($)')) ),
        'upgraded':                 (HARDWARE.ESP32, '<L', (0x730,1,31), (None, None,                           ('Control',     None)) ),
                                    },                      0x730,       (None, None,                           (VIRTUAL,       None)), (None, None) ),
                                    })
SETTING_11_1_0_2['webcam_config'][1].update({
        'awb':                      (HARDWARE.ESP32 ^ HARDWARE.ESP32S3,
                                                     '<L', (0x44C,1, 4), (None, None,                           ('Control',     '"WCAWB {}".format($)')) ),
        'awb_gain':                 (HARDWARE.ESP32 ^ HARDWARE.ESP32S3,
                                                     '<L', (0x44C,1, 5), (None, None,                           ('Control',     '"WCAWBGain {}".format($)')) ),
        'aec':                      (HARDWARE.ESP32 ^ HARDWARE.ESP32S3,
                                                     '<L', (0x44C,1, 6), (None, None,                           ('Control',     '"WCAEC {}".format($)')) ),
        'aec2':                     (HARDWARE.ESP32 ^ HARDWARE.ESP32S3,
                                                     '<L', (0x44C,1, 7), (None, None,                           ('Control',     '"WCAECDSP {}".format($)')) ),
        'agc':                      (HARDWARE.ESP32 ^ HARDWARE.ESP32S3,
                                                     '<L', (0x44C,1, 8), (None, None,                           ('Control',     '"WCAGC {}".format($)')) ),
        'raw_gma':                  (HARDWARE.ESP32 ^ HARDWARE.ESP32S3,
                                                     '<L', (0x44C,1, 9), (None, None,                           ('Control',     '"WCGammaCorrect {}".format($)')) ),
        'lenc':                     (HARDWARE.ESP32 ^ HARDWARE.ESP32S3,
                                                     '<L', (0x44C,1,10), (None, None,                           ('Control',     '"WCLensCorrect {}".format($)')) ),
        'colorbar':                 (HARDWARE.ESP32 ^ HARDWARE.ESP32S3,
                                                     '<L', (0x44C,1,11), (None, None,                           ('Control',     '"WCColorbar {}".format($)')) ),
        'wpc':                      (HARDWARE.ESP32 ^ HARDWARE.ESP32S3,
                                                     '<L', (0x44C,1,12), (None, None,                           ('Control',     '"WCWPC {}".format($)')) ),
        'dcw':                      (HARDWARE.ESP32 ^ HARDWARE.ESP32S3,
                                                     '<L', (0x44C,1,13), (None, None,                           ('Control',     '"WCDCW {}".format($)')) ),
        'bpc':                      (HARDWARE.ESP32 ^ HARDWARE.ESP32S3,
                                                     '<L', (0x44C,1,14), (None, None,                           ('Control',     '"WCBPC {}".format($)')) ),
        'feature':                  (HARDWARE.ESP32 ^ HARDWARE.ESP32S3,
                                                     '<L', (0x44C,2,17), (None, '0 <= $ <= 2',                  ('Control',     '"WCFeature {}".format($)')) ),
                                    })
SETTING_11_1_0_2['webcam_config_esp32s3'][1].update({
        'awb':                      (HARDWARE.ESP32S3,
                                                     '<L', (0x460,1, 4), (None, None,                           ('Control',     '"WCAWB {}".format($)')) ),
        'awb_gain':                 (HARDWARE.ESP32S3,
                                                     '<L', (0x460,1, 5), (None, None,                           ('Control',     '"WCAWBGain {}".format($)')) ),
        'aec':                      (HARDWARE.ESP32S3,
                                                     '<L', (0x460,1, 6), (None, None,                           ('Control',     '"WCAEC {}".format($)')) ),
        'aec2':                     (HARDWARE.ESP32S3,
                                                     '<L', (0x460,1, 7), (None, None,                           ('Control',     '"WCAECDSP {}".format($)')) ),
        'agc':                      (HARDWARE.ESP32S3,
                                                     '<L', (0x460,1, 8), (None, None,                           ('Control',     '"WCAGC {}".format($)')) ),
        'raw_gma':                  (HARDWARE.ESP32S3,
                                                     '<L', (0x460,1, 9), (None, None,                           ('Control',     '"WCGammaCorrect {}".format($)')) ),
        'lenc':                     (HARDWARE.ESP32S3,
                                                     '<L', (0x460,1,10), (None, None,                           ('Control',     '"WCLensCorrect {}".format($)')) ),
        'colorbar':                 (HARDWARE.ESP32S3,
                                                     '<L', (0x460,1,11), (None, None,                           ('Control',     '"WCColorbar {}".format($)')) ),
        'wpc':                      (HARDWARE.ESP32S3,
                                                     '<L', (0x460,1,12), (None, None,                           ('Control',     '"WCWPC {}".format($)')) ),
        'dcw':                      (HARDWARE.ESP32S3,
                                                     '<L', (0x460,1,13), (None, None,                           ('Control',     '"WCDCW {}".format($)')) ),
        'bpc':                      (HARDWARE.ESP32S3,
                                                     '<L', (0x460,1,14), (None, None,                           ('Control',     '"WCBPC {}".format($)')) ),
        'feature':                  (HARDWARE.ESP32S3,
                                                     '<L', (0x460,2,17), (None, '0 <= $ <= 2',                  ('Control',     '"WCFeature {}".format($)')) ),
                                    })
SETTING_11_1_0_2['webcam_config_esp32s2'][1].update({
        'awb':                      (HARDWARE.ESP32S2,
                                                     '<L', (0x45C,1, 4), (None, None,                           ('Control',     '"WCAWB {}".format($)')) ),
        'awb_gain':                 (HARDWARE.ESP32S2,
                                                     '<L', (0x45C,1, 5), (None, None,                           ('Control',     '"WCAWBGain {}".format($)')) ),
        'aec':                      (HARDWARE.ESP32S2,
                                                     '<L', (0x45C,1, 6), (None, None,                           ('Control',     '"WCAEC {}".format($)')) ),
        'aec2':                     (HARDWARE.ESP32S2,
                                                     '<L', (0x45C,1, 7), (None, None,                           ('Control',     '"WCAECDSP {}".format($)')) ),
        'agc':                      (HARDWARE.ESP32S2,
                                                     '<L', (0x45C,1, 8), (None, None,                           ('Control',     '"WCAGC {}".format($)')) ),
        'raw_gma':                  (HARDWARE.ESP32S2,
                                                     '<L', (0x45C,1, 9), (None, None,                           ('Control',     '"WCGammaCorrect {}".format($)')) ),
        'lenc':                     (HARDWARE.ESP32S2,
                                                     '<L', (0x45C,1,10), (None, None,                           ('Control',     '"WCLensCorrect {}".format($)')) ),
        'colorbar':                 (HARDWARE.ESP32S2,
                                                     '<L', (0x45C,1,11), (None, None,                           ('Control',     '"WCColorbar {}".format($)')) ),
        'wpc':                      (HARDWARE.ESP32S2,
                                                     '<L', (0x45C,1,12), (None, None,                           ('Control',     '"WCWPC {}".format($)')) ),
        'dcw':                      (HARDWARE.ESP32S2,
                                                     '<L', (0x45C,1,13), (None, None,                           ('Control',     '"WCDCW {}".format($)')) ),
        'bpc':                      (HARDWARE.ESP32S2,
                                                     '<L', (0x45C,1,14), (None, None,                           ('Control',     '"WCBPC {}".format($)')) ),
        'feature':                  (HARDWARE.ESP32S2,
                                                     '<L', (0x45C,2,17), (None, '0 <= $ <= 2',                  ('Control',     '"WCFeature {}".format($)')) ),
                                    })
SETTING_11_1_0_2['flag5'][1].update ({
        'mqtt_persistent':          (HARDWARE.ESP,   '<L', (0xFB4,1,26), (None, None,                           ('SetOption',   '"SO140 {}".format($)')) ),
                                    })
# ======================================================================
SETTING_11_1_0_3 = copy.deepcopy(SETTING_11_1_0_2)
SETTING_11_1_0_3.update             ({
    'flag6':                        (HARDWARE.ESP,   '<L',  0xF74,       (None, None,                           (INTERNAL,      None)), '"0x{:08x}".format($)' ),
                                    })
SETTING_11_1_0_3['flag5'][1].update ({
        'gui_module_name':          (HARDWARE.ESP,   '<L', (0xFB4,1,27), (None, None,                           ('SetOption',   '"SO141 {}".format($)')) ),
                                    })
SETTING_11_1_0_3['webcam_config2'][1].update({
        'auth':                     (HARDWARE.ESP32, '<L', (0x730,1,28), (None, '0 <= $ <= 1',                  ('Control',     '"WCSAuth {}".format($)')) ),
                                    })
# ======================================================================
SETTING_11_1_0_4 = copy.deepcopy(SETTING_11_1_0_3)
SETTING_11_1_0_4['sbflag1'][1].update({
        'serbridge_console':        (HARDWARE.ESP,   '<L', (0xFA0,1,11), (None, '0 <= $ <= 1',                  ('Serial',      '"SSerialSend9 {}".format($)')) ),
                                    })
SETTING_11_1_0_4['flag5'][1].update ({
        'wait_for_wifi_result':     (HARDWARE.ESP,   '<L', (0xFB4,1,28), (None, None,                           ('SetOption',   '"SO142 {}".format($)')) ),
                                    })
# ======================================================================
SETTING_12_0_1_2 = copy.copy(SETTING_11_1_0_4)
SETTING_12_0_1_2.update             ({
    'dns_timeout':                  (HARDWARE.ESP,   '<H',  0x4C8,       (None, '100 <= $ <= 20000',            ('Wifi',        '"DnsTimeout {}".format($)')) ),
                                    })
# ======================================================================
SETTING_12_0_2_2 = copy.copy(SETTING_12_0_1_2)
SETTING_12_0_2_2.update             ({
    'global_sensor_index':          (HARDWARE.ESP,   'B',   0x4C5,       ([3], '0 <= $ <= 251',                 ('Sensor',      None)) ),
                                    })
# ======================================================================
SETTING_12_0_2_4 = copy.deepcopy(SETTING_12_0_2_2)
SETTING_12_0_2_4.update             ({
    'modbus_sbaudrate':             (HARDWARE.ESP,   'B',   0xF61,       (None, '1 <= $ <= 384',                ('Serial',      '"ModbusBaudrate {}".format($)')), ('$ * 300','$ // 300') ),
    'modbus_sconfig':               (HARDWARE.ESP,   'B',   0xF62,       (None, None,                           ('Serial',      '"ModbusSerialConfig {}".format(("5N1","6N1","7N1","8N1","5N2","6N2","7N2","8N2","5E1","6E1","7E1","8E1","5E2","6E2","7E2","8E2","5O1","6O1","7O1","8O1","5O2","6O2","7O2","8O2")[$ % 24])')) ),
                                    })
SETTING_12_0_2_4['flag5'][1].update ({
        'zigbee_no_batt_autoprobe': (HARDWARE.ESP,   '<L', (0xFB4,1,29), (None, None,                           ('SetOption',   '"SO143 {}".format($)')) ),
        'zigbee_include_time':      (HARDWARE.ESP,   '<L', (0xFB4,1,30), (None, None,                           ('SetOption',   '"SO144 {}".format($)')) ),
                                    })
SETTING_12_0_2_4.pop('energy_kWhtoday',None)
SETTING_12_0_2_4.pop('energy_kWhyesterday',None)
SETTING_12_0_2_4.pop('energy_kWhtotal',None)
# ======================================================================
SETTING_12_1_0_1 = copy.deepcopy(SETTING_12_0_2_4)
SETTING_12_1_0_1['flag5'][1].update ({
        'mqtt_status_retain':       (HARDWARE.ESP,   '<L', (0xFB4,1,31), (None, None,                           ('MQTT',        '"StatusRetain {}".format($)')) ),
                                    })
# ======================================================================
SETTING_12_1_1_1 = copy.deepcopy(SETTING_12_1_0_1)
SETTING_12_1_1_1.update             ({
    'flag6':                        (HARDWARE.ESP, {
        'use_esp32_temperature':    (HARDWARE.ESP,   '<L', (0xF74,1, 0), (None, None,                           ('SetOption',   '"SO146 {}".format($)')) ),
                                    },                      0xF74,       (None, None,                           (VIRTUAL,       None)), (None, None) ),
                                    })
# ======================================================================
SETTING_12_1_1_2 = copy.deepcopy(SETTING_12_1_1_1)
SETTING_12_1_1_2['flag6'][1].update({
        'mqtt_disable_sserialrec':  (HARDWARE.ESP,   '<L', (0xF74,1, 1), (None, None,                           ('SetOption',   '"SO147 {}".format($)')) ),
                                    })
# ======================================================================
SETTING_12_1_1_3 = copy.copy(SETTING_12_1_1_2)
SETTING_12_1_1_3.update             ({
    'touch_threshold':              (HARDWARE.ESP,   '<L',  0xF70,       (None, None,                           ('Management',  '"TouchThres {}".format($)')) ),
                                    })
# ======================================================================
SETTING_12_1_1_5 = copy.deepcopy(SETTING_12_1_1_3)
SETTING_12_1_1_5['mbflag2'][1].update({
        'sunrise_dawn_angle':       (HARDWARE.ESP,   '<L', (0xFD8,2,28), (None, '0 <= $ <= 3',                  ('Management',  '"Sunrise {}".format($)')) ),
                                    })
# ======================================================================
SETTING_12_1_1_6 = copy.copy(SETTING_12_1_1_5)
SETTING_12_1_1_6.update             ({
    'webcam_clk':                   (HARDWARE.ESP32, 'B',   0x72F,       (None, '10 <= $ <= 200',               ('Control',     '"WcClock {}".format($)')) ),
                                    })
# ======================================================================
SETTING_12_2_0_2 = copy.deepcopy(SETTING_12_1_1_6)
SETTING_12_2_0_2.pop('energy_kWhtotal',None)
SETTING_12_2_0_2.update             ({
    'energy_power_calibration2':    (HARDWARE.ESP,   '<L',  0x370,       (None, None,                           ('Power',       '"PowerSet2 {}".format($)')) ),
    'energy_voltage_calibration2':  (HARDWARE.ESP,   '<L',  0x374,       (None, None,                           ('Power',       '"VoltageSet2 {}".format($)')) ),
    'energy_current_calibration2':  (HARDWARE.ESP,   '<L',  0x378,       (None, None,                           ('Power',       '"CurrentSet2 {}".format($)')) ),
    'energy_kWhdoy':                (HARDWARE.ESP,   '<H',  0x3A4,       (None, None,                           ('Power',       None)) ),
    'energy_min_power':             (HARDWARE.ESP,   '<H',  0x3A6,       (None, None,                           ('Power',       '"PowerLow {}".format($)')) ),
    'pn532_password':               (HARDWARE.ESP,   '<L',  0x3A8,       (None, None,                           ('Sensor',      '"Sensor40 AUTH,{},{}".format($, @["pn532_pack"])')) ),
    'pn532_pack':                   (HARDWARE.ESP,   '<H',  0x576,       (None, None,                           ('Sensor',      None)) ),
                                    })
# ======================================================================
SETTING_12_2_0_4 = copy.deepcopy(SETTING_12_2_0_2)
SETTING_12_2_0_4.update             ({
    'artnet_universe':              (HARDWARE.ESP,   '<H',  0x734,       (None, None,                           ('Light',       None)) ),
                                    })
SETTING_12_2_0_4['flag6'][1].update ({
        'artnet_autorun':           (HARDWARE.ESP,   '<L', (0xF74,1, 2), (None, None,                           ('SetOption',   '"SO148 {}".format($)')) ),
                                    })
# ======================================================================
SETTING_12_2_0_5 = copy.copy(SETTING_12_2_0_4)
SETTING_12_2_0_5.update             ({
    'modbus_sbaudrate':             (HARDWARE.ESP,   '<H',  0x736,       (None, '1 <= $ <= 384',                ('Serial',      '"ModbusBaudrate {}".format($)')), ('$ * 300','$ // 300') ),
                                    })
# ======================================================================
SETTING_12_2_0_6 = copy.copy(SETTING_12_2_0_5)
SETTING_12_2_0_6.update             ({
    'shutter_motorstop':            (HARDWARE.ESP,   '<H',  0x738,       (None, None,                           ('Shutter',     '"ShutterMotorStop {}".format($)')) ),
                                    })
# ======================================================================
SETTING_12_3_1_1 = copy.deepcopy(SETTING_12_2_0_6)
SETTING_12_3_1_1['flag6'][1].update ({
        'dns_ipv6_priority':        (HARDWARE.ESP,   '<L', (0xF74,1, 3), (None, None,                           ('SetOption',   '"SO149 {}".format($)')) ),
                                    })
# ======================================================================
SETTING_12_3_1_5 = copy.deepcopy(SETTING_12_3_1_1)
SETTING_12_3_1_5['flag6'][1].update ({
        'no_voltage_common':        (HARDWARE.ESP,   '<L', (0xF74,1, 4), (None, None,                           ('SetOption',   '"SO150 {}".format($)')) ),
        'matter_enabled':           (HARDWARE.ESP,   '<L', (0xF74,1, 5), (None, None,                           ('SetOption',   '"SO151 {}".format($)')) ),
                                    })
# ======================================================================
SETTING_12_4_0_2 = copy.deepcopy(SETTING_12_3_1_5)
SETTING_12_4_0_2['mbflag2'][1].update({
        'tariff_forced':            (HARDWARE.ESP,   '<L', (0xFD8,2,26), (None, '0 <= $ <= 2',                  ('Power',       None)) ),
                                    })
SETTING_12_4_0_2['teleinfo'][1].update({
        'show_stats':               (HARDWARE.ESP,   '<L', (0xFA4,1,12), (None, None,                           ('Power',       None)) ),
                                    })
# ======================================================================
SETTING_12_4_0_5 = copy.copy(SETTING_12_4_0_2)
SETTING_12_4_0_5.update             ({
    'shutter_opentime':             (HARDWARE.ESP82, '<H',  0xE40,       ([4],  None,                           ('Shutter',     '"ShutterOpenDuration{} {:.1f}".format(#+1,float($)/10.0)')) ),
    'shutter_closetime':            (HARDWARE.ESP82, '<H',  0xE48,       ([4],  None,                           ('Shutter',     '"ShutterCloseDuration{} {:.1f}".format(#+1,float($)/10.0)')) ),
    'shuttercoeff':                 (HARDWARE.ESP82, '<H',  0xE50,       ([5,4],None,                           ('Shutter',     'list("ShutterCalibration{} {}".format(k+1, list(",".join(str(@["shuttercoeff"][i][j]) for i in range(0, len(@["shuttercoeff"]))) for j in range(0, len(@["shuttercoeff"][0])))[k]) for k in range(0,len(@["shuttercoeff"][0])))')) ),
    'shutter_set50percent':         (HARDWARE.ESP82, 'B',   0xE7C,       ([4],  None,                           ('Shutter',     '"ShutterSetHalfway{} {}".format(#+1,$)')) ),
    'shutter_position':             (HARDWARE.ESP82, 'B',   0xE80,       ([4],  None,                           ('Shutter',     '"ShutterPosition{} {}".format(#+1,$)')) ),
    'shutter_startrelay':           (HARDWARE.ESP82, 'B',   0xE84,       ([4],  None,                           ('Shutter',     '"ShutterRelay{} {}".format(#+1,$)')) ),
    'shutter_motordelay':           (HARDWARE.ESP82, 'B',   0xE9A,       ([4],  None,                           ('Shutter',     '"ShutterMotorDelay{} {:.1f}".format(#+1,float($)/20.0)')) ),
    'shutter_accuracy':             (HARDWARE.ESP82, 'B',   0xF00,       (None, None,                           ('Shutter',     None)) ),
    'shutter_button':               (HARDWARE.ESP82, {
        'shutter':                  (HARDWARE.ESP82, '<L', (0xFDC,2, 0), (None, None,                           ('Shutter',     '"ShutterButton{x} {a} {b} {c} {d} {e} {f} {g} {h} {i} {j}".format( \
                                                                                                                                    x=1+@["shutter_button"][#]["shutter"], \
                                                                                                                                    a=#+1, \
                                                                                                                                    b=@["shutter_button"][#]["press_single"], \
                                                                                                                                    c=@["shutter_button"][#]["press_double"], \
                                                                                                                                    d=@["shutter_button"][#]["press_triple"], \
                                                                                                                                    e=@["shutter_button"][#]["press_hold"], \
                                                                                                                                    f=@["shutter_button"][#]["mqtt_broadcast_single"], \
                                                                                                                                    g=@["shutter_button"][#]["mqtt_broadcast_double"], \
                                                                                                                                    h=@["shutter_button"][#]["mqtt_broadcast_triple"], \
                                                                                                                                    i=@["shutter_button"][#]["mqtt_broadcast_hold"], \
                                                                                                                                    j=@["shutter_button"][#]["mqtt_broadcast_all"] \
                                                                                                                                )')), ('$+1','$-1') ),
        'press_single':             (HARDWARE.ESP82, '<L', (0xFDC,6, 2), (None, None,                           ('Shutter',     None)), ('"-" if $==0 else ($-1)<<1','0 if $=="-" else (int(str($),0)>>1)+1') ),
        'press_double':             (HARDWARE.ESP82, '<L', (0xFDC,6, 8), (None, None,                           ('Shutter',     None)), ('"-" if $==0 else ($-1)<<1','0 if $=="-" else (int(str($),0)>>1)+1') ),
        'press_triple':             (HARDWARE.ESP82, '<L', (0xFDC,6,14), (None, None,                           ('Shutter',     None)), ('"-" if $==0 else ($-1)<<1','0 if $=="-" else (int(str($),0)>>1)+1') ),
        'press_hold':               (HARDWARE.ESP82, '<L', (0xFDC,6,20), (None, None,                           ('Shutter',     None)), ('"-" if $==0 else ($-1)<<1','0 if $=="-" else (int(str($),0)>>1)+1') ),
        'mqtt_broadcast_single':    (HARDWARE.ESP82, '<L', (0xFDC,1,26), (None, None,                           ('Shutter',     None)) ),
        'mqtt_broadcast_double':    (HARDWARE.ESP82, '<L', (0xFDC,1,27), (None, None,                           ('Shutter',     None)) ),
        'mqtt_broadcast_triple':    (HARDWARE.ESP82, '<L', (0xFDC,1,28), (None, None,                           ('Shutter',     None)) ),
        'mqtt_broadcast_hold':      (HARDWARE.ESP82, '<L', (0xFDC,1,29), (None, None,                           ('Shutter',     None)) ),
        'mqtt_broadcast_all':       (HARDWARE.ESP82, '<L', (0xFDC,1,30), (None, None,                           ('Shutter',     None)) ),
        'enabled':                  (HARDWARE.ESP82, '<L', (0xFDC,1,31), (None, None,                           ('Shutter',     None)) ),
                                    },                      0xFDC,       ([4], None,                            ('Shutter',     None)), (None, None) ),
    'shutter_options':              (HARDWARE.ESP82, 'B',   0xE78,       ([4],  None,                           ('Shutter',     ('"ShutterInvert{} {}".format(#+1,1 if $ & 1 else 0)',\
                                                                                                                                 '"ShutterLock{} {}".format(#+1,1 if $ & 2 else 0)',\
                                                                                                                                 '"ShutterEnableEndStopTime{} {}".format(#+1,1 if $ & 4 else 0)',\
                                                                                                                                 '"ShutterInvertWebButtons{} {}".format(#+1,1 if $ & 8 else 0)'))) ),
    'shutter_mode':                 (HARDWARE.ESP82, 'B',  0xF43,       (None, '0 <= $ <= 7',                   ('Shutter',     '"ShutterMode {}".format($)')) ),
    'shutter_pwmrange':             (HARDWARE.ESP82, '<H', 0xF4A,       ([2,4],'1 <= $ <= 1023',                ('Shutter',     'list("ShutterPWMRange{} {}".format(k+1, list(" ".join(str(@["shutter_pwmrange"][i][j]) for i in range(0, len(@["shutter_pwmrange"]))) for j in range(0, len(@["shutter_pwmrange"][0])))[k]) for k in range(0,len(@["shutter_pwmrange"][0])))')) ),
    'shutter_motorstop':            (HARDWARE.ESP82, '<H',  0x738,       (None, None,                           ('Shutter',     '"ShutterMotorStop {}".format($)')) ),
    'shutter_tilt_config':          (HARDWARE.ESP82, 'b',   0x508,       ([5,4],None,                           ('Shutter',     'list("ShutterTiltConfig{} {}".format(k+1, list(",".join(str(@["shutter_tilt_config"][i][j]) for i in range(0, len(@["shutter_tilt_config"]))) for j in range(0, len(@["shutter_tilt_config"][0])))[k]) for k in range(0,len(@["shutter_tilt_config"][0])))')) ),
    'shutter_tilt_pos':             (HARDWARE.ESP82, 'b',   0x51C,       ([4],  None,                           ('Shutter',     None)) ),
                                    })
# ======================================================================
SETTING_12_5_0_1 = copy.deepcopy(SETTING_12_4_0_2)
SETTING_12_5_0_1['flag6'][1].update ({
        'bistable_single_pin':      (HARDWARE.ESP,   '<L', (0xF74,1, 6), (None, None,                           ('SetOption',   '"SO152 {}".format($)')) ),
                                    })
# ======================================================================
SETTING_12_5_0_3 = copy.deepcopy(SETTING_12_5_0_1)
SETTING_12_5_0_3['flag6'][1].update ({
        'berry_no_autoexec':        (HARDWARE.ESP,   '<L', (0xF74,1, 7), (None, None,                           ('SetOption',   '"SO153 {}".format($)')) ),
        'berry_light_scheme':       (HARDWARE.ESP,   '<L', (0xF74,1, 8), (None, None,                           ('SetOption',   '"SO154 {}".format($)')) ),
                                    })
