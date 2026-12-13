<div align="center">

<img src="assets/banner.svg" alt="Reverse engineering five crackmes: animated hex rain banner" width="100%">

<br>

![Type](https://img.shields.io/badge/TYPE-REVERSE%20ENGINEERING-22c55e?style=for-the-badge&labelColor=03110a)
![Levels](https://img.shields.io/badge/LEVELS-0%20TO%204-22d3ee?style=for-the-badge&labelColor=03110a)
![Target](https://img.shields.io/badge/TARGET-PE32%20%C2%B7%20MINGW-fbbf24?style=for-the-badge&labelColor=03110a)
![Tools](https://img.shields.io/badge/TOOLS-GHIDRA%20%C2%B7%20OBJDUMP%20%C2%B7%20PYTHON-a78bfa?style=for-the-badge&labelColor=03110a)
![Handling](https://img.shields.io/badge/BINARIES-NEVER%20EXECUTED-f43f5e?style=for-the-badge&labelColor=03110a)

**Five small Windows crackmes, each one teaching one idea more than the one before.**

`strings` → a cross-reference → a one-byte patch → a password built on the stack → an encryptor reproduced in Python.

</div>

---

## 📟 Lab sheet

| | |
|---|---|
| **Targets** | Five 32-bit Windows console programs (PE32, built with MinGW), `Level-0.exe` to `Level-4.exe` |
| **Work done** | Static analysis only: `file`, `strings`, `objdump`, Ghidra, and Python to reproduce algorithms |
| **Patching** | One byte, changed in a **copy** of the file. The patched copy was disassembled and **never run**. |
| **Safety** | The binaries are CTF challenges, but I treated them as untrusted |

| Level | Idea | Result |
|:-:|---|---|
| **0** | Enumerate the file and read printable strings | Flag found with `strings` |
| **1** | Follow a string to the function that uses it and read a hard-coded comparison | Lucky number `1709` |
| **2** | Rebuild a string assembled on the stack, and patch the authentication jump | Flag and the patched instruction |
| **3** | A master password stored obfuscated and XOR-ed at run time | `THMctf-L4` |
| **4** | An encryptor: reproduce its algorithm to recover the plaintext | `Alan Turing Was a Geniuse` |

> [!NOTE]
> **About the screenshots.** `02`, `04` and `08` are my own Ghidra screenshots. The other images are Kali terminal screenshots built from the real output of the commands shown on them, run against the lab binaries. All of them are included unchanged.

---

## 📑 Contents

1. [Answers](#-answers)
2. [Level 0](#-level-0-enumerate-the-file)
3. [Level 1](#-level-1-follow-a-string-to-the-comparison)
4. [Level 2](#-level-2-a-rebuilt-string-and-a-patch)
5. [Level 3](#-level-3-a-master-password-hidden-by-xor)
6. [Level 4](#-level-4-reproduce-the-encryptor)
7. [Reproduce the numbers](#-reproduce-the-numbers)
8. [Lessons learned](#-lessons-learned)
9. [Notes and limits](#-notes-and-limits)

---

## ✅ Answers

| Level | Question | Answer |
|:-:|---|---|
| 0 | Flag | `L3v3lZ340_is_D02e` |
| 1 | Lucky number | `1709` |
| 2 | Flag | `L3_1s_20t_Th3_L131t` |
| 2 | Which instruction did you modify? | `JNZ` |
| 3 | Master password | `THMctf-L4` |
| 4 | Plaintext | `Alan Turing Was a Geniuse` |

> [!TIP]
> **On the Level 2 instruction.** The original instruction is `JNZ`, which `objdump` prints as `jne` (the same opcode, `75`). I changed it to `JZ` (`74`). The question asks for three letters, so `JNZ` is what I submitted. If an answer box ever refuses it, `JNE` is the same opcode.

---

## 0️⃣ Level 0: enumerate the file

This level teaches basic file enumeration. `file` shows a 32-bit Windows console executable. Printing strings of 10 to 100 characters keeps the noise low, and the flag sits right next to the program's own messages: the string is followed by "That was easy....Bruh!!!", "Dont Worry its a start ;)" and the prompt "Enter The Flag ::".

```bash
file Level-0.exe
strings Level-0.exe | grep -E '.{10,100}' | grep -B3 -A4 'L3v3lZ340'
```

![Level 0: strings output around the flag](images/01_level0_strings.png)

**Flag:**

```
L3v3lZ340_is_D02e
```

---

## 1️⃣ Level 1: follow a string to the comparison

Level 1 has no flag in its strings, but it contains three messages: "Thats ur lucky number !!!", "Try again " and "N00b a day, pro for life". In Ghidra, following the references of the first string leads to a single reference, at `0040141f`, inside the check function.

![Level 1 in Ghidra: the reference to the string](images/02_level1_ghidra_xref.png)

The disassembly of that function shows the whole logic. The argument is compared with a constant. If it is equal, the program prints "Thats ur lucky number !!!" (the string at `0x4b1045`). Otherwise it prints "Try again ". With no argument at all, `main` prints "N00b a day, pro for life".

```nasm
cmp DWORD PTR [ebp+0x8], 0x6ad
jne 0x40142d
mov DWORD PTR [esp], 0x4b1045    ; "Thats ur lucky number !!!"
```

The constant is hexadecimal, so it is converted to decimal:

![Level 1: the comparison and the conversion to decimal](images/03_level1_compare_and_decimal.png)

```
0x6ad = 6 x 256 + 10 x 16 + 13 = 1536 + 160 + 13 = 1709
```

**Lucky number:**

```
1709
```

---

## 2️⃣ Level 2: a rebuilt string and a patch

Level 2 is the level about a suspicious app that lets employees secretly share files, and the app wants a key. There are two questions: the flag, and which instruction was modified to bypass authentication.

In Ghidra the decompiler shows a `strcmp` between the argument and a string held in local variables, and the success branch prints "Get Ready For L4 ;)". The five local variables are initialised with hexadecimal constants, so the key is never stored as a readable string.

![Level 2 in Ghidra: strcmp and the success branch](images/04_level2_ghidra_strcmp.png)

The disassembly shows the five constants being written to the stack, followed by the call to `strcmp` and a `jne` that skips the success message:

```bash
objdump -d -M intel --start-address=0x401416 --stop-address=0x401450 Level-2.exe | tail -n +4
```

![Level 2: the five constants, the call and the jne](images/05_level2_stack_constants.png)

### Decoding the key

The constants are stored little-endian, so the bytes of each dword are read back to front. Packing them in order gives the key:

| Constant | Bytes in memory | Text |
|---|---|---|
| `0x315f334c` | `4c 33 5f 31` | `L3_1` |
| `0x30325f73` | `73 5f 32 30` | `s_20` |
| `0x68545f74` | `74 5f 54 68` | `t_Th` |
| `0x314c5f33` | `33 5f 4c 31` | `3_L1` |
| `0x00743133` | `33 31 74 00` | `31t` + terminator |

![Level 2: the decoded flag](images/06_level2_decoded_flag.png)

The result has the shape `**_**_***_***_*****` that the question asks for.

**Flag:**

```
L3_1s_20t_Th3_L131t
```

### The patch

The decision is at `0040144d`. The program tests the result of `strcmp` and takes `jne` (opcode `75 21`) to the failure message when the key is wrong. Changing the first byte from `75` to `74` turns `JNZ` into `JZ`, so a wrong key now goes to the success branch. The byte sits at file offset `0x84d`, and it was changed in a copy of the file. The copy was disassembled to confirm the new instruction, and it was **not run**.

![Level 2: the patch from JNZ to JZ](images/07_level2_patch_jnz_to_jz.png)

| | Before | After |
|---|---|---|
| Opcode bytes | `75 21` | `74 21` |
| Instruction | `jne 0x401470` | `je 0x401470` |
| Meaning | wrong key, go to the failure message | wrong key, go to the success branch |

**Instruction modified:**

```
JNZ
```

---

## 3️⃣ Level 3: a master password hidden by XOR

Level 3 prompts with "Enter the flag ::" and prints "Rooted !!!" when the answer is right, otherwise "-_-". The story is about a fired developer who deleted the code that decrypts the stored password, so the job is to recover the master password from the binary.

In Ghidra, following "Rooted !!!" leads to a function that builds a string with `FUN_00401410`, copies 24 characters one by one into a local buffer `local_40`, and compares the user's input to it with `strcmp`. So the master password is the string that `FUN_00401410` produces.

![Level 3 in Ghidra: the Rooted branch](images/08_level3_ghidra_rooted.png)

Inside `FUN_00401410` the disassembly writes nine characters to the stack as two dwords and a word, sets a key of `7`, and loops over them with `xor`.

```bash
objdump -d -M intel --start-address=0x401417 --stop-address=0x401432 Level-3.exe | tail -n +4
```

![Level 3: the encoded bytes and the key 0x7](images/09_level3_encoded_bytes.png)

| Constant | Bytes in memory | Text |
|---|---|---|
| `0x634d4854` | `54 48 4d 63` | `THMc` |
| `0x4c2d6674` | `74 66 2d 4c` | `tf-L` |
| `0x0034` (word) | `34 00` | `4` + terminator |
| `0x7` (dword) | `07 00 00 00` | the XOR key |

![Level 3: before and after the XOR](images/10_level3_before_after_xor.png)

The password the lab expects is the string as stored **before** the XOR loop changes it, which is also what public write-ups for this exercise describe (read the memory before the loop runs). I confirmed the string statically from the stored bytes, and the lab accepted this answer.

**Master password:**

```
THMctf-L4
```

---

## 4️⃣ Level 4: reproduce the encryptor

Level 4 does not ask for input. It prints an encrypted-looking line, and the task is to recover what was encrypted.

In the disassembly, `main` builds the plaintext from constants on the stack, and then calls the routine at `00401453`, which loops over every character. A helper at `00401410` tests whether the index is a prime number (indexes 0 to 3 count as prime). If it is, the character is XOR-ed with its own index. Otherwise it is XOR-ed with `0x37`. The result is printed with `printf`.

```bash
objdump -d -M intel --start-address=0x4014f4 --stop-address=0x401530 Level-4.exe | tail -n +4
```

![Level 4: the plaintext constants](images/11_level4_plaintext_constants.png)

| Constant | Bytes in memory | Text |
|---|---|---|
| `0x6e616c41` | `41 6c 61 6e` | `Alan` |
| `0x72755420` | `20 54 75 72` | ` Tur` |
| `0x20676e69` | `69 6e 67 20` | `ing ` |
| `0x20736157` | `57 61 73 20` | `Was ` |
| `0x65472061` | `61 20 47 65` | `a Ge` |
| `0x7375696e` | `6e 69 75 73` | `nius` |
| `0x0065` (word) | `65 00` | `e` + terminator |

Reproducing the same rule in Python on that plaintext gives the same printed line as the program (the control byte `0x17` shows as `↨` in the console), which confirms the plaintext and the algorithm:

![Level 4: the reproduced encryption](images/12_level4_reproduce_encryption.png)

The last letter "e" is really in the binary (the last constant is `0x65`), so it is part of the answer.

**Plaintext:**

```
Alan Turing Was a Geniuse
```

---

## 🧮 Reproduce the numbers

The decoding of Levels 2 to 4 is the same trick each time, shown in one picture:

<div align="center">
<img src="assets/stack-decoder.svg" alt="Little-endian decoder: constants on the stack turned back into text" width="100%">
</div>

`scripts/reloaded_checks.py` repeats all of it from the constants visible in the screenshots (standard library only):

```bash
python3 scripts/reloaded_checks.py
```

```
Level 1 lucky number : 1709
Level 2 flag         : L3_1s_20t_Th3_L131t | shape **_**_***_***_*****
Level 2 patch        : byte 0x75 (jne/JNZ) -> 0x74 (je/JZ) at VA 0x40144d = file offset 0x84d
Level 3 stored string: THMctf-L4 | after XOR with 7: 534f4a6473612a4b33
Level 4 plaintext    : Alan Turing Was a Geniuse (25 characters)
Level 4 ciphertext   : 416d636d175142755e59502b606c441756317076595e426452
Level 4 matches the screenshot : True
```

The ciphertext line is the same hex string that appears in screenshot 12, so the reproduced rule (prime index: XOR with the index, otherwise XOR with `0x37`) matches the one I wrote in Python on Kali.

---

## 💡 Lessons learned

1. **Start with `strings`, but filter it.** A length filter such as `.{10,100}` removes most noise and surfaced the Level 0 flag at once.
2. **Strings lead to logic.** A message like "Thats ur lucky number !!!" is the fastest way into the one function that matters, through its cross-references.
3. **Read constants the right way.** Values written to the stack as dwords are little-endian. Text built this way never shows up in `strings`.
4. **A patch can be one byte.** Turning `JNZ` (`75`) into `JZ` (`74`) flips the whole authentication decision. Check the file offset against the virtual address (`0x40144d` is file offset `0x84d`).
5. **Obfuscation has to exist in memory at some point.** In Level 3 the password must be readable before the XOR loop, which is why reading memory before the loop works.
6. **Reproduce the algorithm to prove it.** In Level 4, re-implementing the encryptor and getting the same output is stronger evidence than reading the code alone.
7. **Treat challenge binaries carefully.** Everything here was done with static tools, and the one patch was applied to a copy and only disassembled.

---

## 📝 Notes and limits

- The original `Level-*.exe` files are **not** in this repository. `scripts/reloaded_checks.py` works from the constants quoted in the screenshots, not from the binaries.
- The patched copy of Level 2 was only disassembled, never executed.
- Screenshots `01`, `03`, `05`, `06`, `07`, `09`, `10`, `11` and `12` are terminal screenshots built from real command output, as stated above.
- All screenshots are unmodified.

**Tools:** `file`, `strings`, `objdump -d -M intel`, Ghidra (references, decompiler), Python 3 (`struct`, XOR and prime-index reproduction), `od` and `dd` (byte-level patch on a copy).

---

<div align="center">

<sub>exploitcartel ⚡ every password lives in memory for a moment</sub>

</div>
