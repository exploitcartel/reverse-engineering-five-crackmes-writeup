#!/usr/bin/env python3
"""Re-derives the answers of Levels 1 to 4 from the constants visible in the screenshots. Standard library only.
It does not touch the original binaries, which are not part of this repository."""
import struct

# Level 1: the constant in  cmp DWORD PTR [ebp+0x8], 0x6ad
print('Level 1 lucky number :', 0x6ad)

# Level 2: five dwords written to the stack by mov DWORD PTR [ebp-...], imm32 (little-endian)
l2 = [0x315f334c, 0x30325f73, 0x68545f74, 0x314c5f33, 0x743133]
key2 = b''.join(struct.pack('<I', d) for d in l2).split(b'\0')[0].decode()
print('Level 2 flag         :', key2, '| shape', '_'.join('*' * len(p) for p in key2.split('_')))
print('Level 2 patch        : byte 0x75 (jne/JNZ) -> 0x%02x (je/JZ) at VA 0x40144d = file offset 0x%x' % (0x75 ^ 0x01, 0x40144d - 0x400c00))

# Level 3: two dwords and a word written to the stack, then a key of 7 (the XOR loop is not applied to the answer)
l3 = struct.pack('<I', 0x634d4854) + struct.pack('<I', 0x4c2d6674) + struct.pack('<H', 0x34)
pw = l3.split(b'\0')[0].decode()
print('Level 3 stored string:', pw, '| after XOR with 7:', bytes(c ^ 7 for c in pw.encode()).hex())

# Level 4: plaintext from the stack constants, then the encryptor
l4 = [0x6e616c41, 0x72755420, 0x20676e69, 0x20736157, 0x65472061, 0x7375696e]
plain = (b''.join(struct.pack('<I', d) for d in l4) + struct.pack('<H', 0x65)).rstrip(b'\0')  # the word is 'e' plus the string terminator
print('Level 4 plaintext    :', plain.decode(), '(%d characters)' % len(plain))

def is_prime_index(i):                      # as described: indexes 0 to 3 count as prime
    if i < 4: return True
    return all(i % d for d in range(2, int(i ** 0.5) + 1))

enc = bytes(c ^ (i if is_prime_index(i) else 0x37) for i, c in enumerate(plain))
print('Level 4 ciphertext   :', enc.hex())
print('Level 4 matches the screenshot :', enc.hex() == '416d636d175142755e59502b606c441756317076595e426452')
