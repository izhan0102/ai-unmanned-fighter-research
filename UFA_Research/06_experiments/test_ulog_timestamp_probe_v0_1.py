import struct,unittest
from ulog_timestamp_probe_v0_1 import MAGIC,parse_prefix


def frame(kind,payload):return struct.pack('<HB',len(payload),ord(kind))+payload
def header():return MAGIC+b'\x01'+struct.pack('<Q',123)
def flags():return frame('B',bytes(40))


class TimestampTests(unittest.TestCase):
    def test_definition_subscription_and_frame_offset(self):
        raw=header()+flags()+frame('F',b'vehicle_status:uint64_t timestamp;uint8_t ignored;')
        raw+=frame('A',b'\x00'+struct.pack('<H',7)+b'vehicle_status')
        offset=len(raw);raw+=frame('D',struct.pack('<HQB',7,987654321,99))
        out=parse_prefix(raw)
        self.assertEqual(out['vehicle_status_timestamps'][0]['timestamp_integer'],987654321)
        self.assertEqual(out['vehicle_status_timestamps'][0]['frame_offset'],offset)

    def test_incomplete_frame_is_not_fabricated(self):
        raw=header()+flags()+struct.pack('<HB',100,ord('D'))+b'abc'
        out=parse_prefix(raw);self.assertTrue(out['partial_final_frame']);self.assertFalse(out['vehicle_status_timestamps'])

    def test_unknown_flags_and_wrong_timestamp_layout_rejected(self):
        bad=bytearray(40);bad[8]=2
        with self.assertRaises(ValueError):parse_prefix(header()+frame('B',bad))
        raw=header()+flags()+frame('F',b'vehicle_status:uint8_t other;uint64_t timestamp;')
        raw+=frame('A',b'\x00'+struct.pack('<H',7)+b'vehicle_status')+frame('D',struct.pack('<HQ',7,123))
        with self.assertRaises(ValueError):parse_prefix(raw)


if __name__=='__main__':unittest.main()
