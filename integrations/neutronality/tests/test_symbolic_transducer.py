import unittest
from integrations.neutronality.symbolic_transducer import encode_bytes, decode_bytes, encode_text, decode_text, visual_tokens

class SymbolicTransducerTests(unittest.TestCase):
    def test_binary_round_trip(self):
        source=bytes(range(256))
        self.assertEqual(decode_bytes(encode_bytes(source)),source)
    def test_unicode_text_round_trip(self):
        source="NEXUS • မြန်မာ • ◈"
        self.assertEqual(decode_text(encode_text(source)),source)
    def test_empty_round_trip(self):
        self.assertEqual(decode_bytes(encode_bytes(b"")),b"")
    def test_corruption_is_detected(self):
        encoded=encode_bytes(b"mesh pulse")
        changed=encoded[:-1]+("0" if encoded[-1]!="0" else "1")
        with self.assertRaises(ValueError):decode_bytes(changed)
    def test_visual_tokens_are_derived(self):
        encoded=encode_bytes(b"A")
        self.assertEqual(len(visual_tokens(encoded)),1)

if __name__=="__main__":unittest.main()
