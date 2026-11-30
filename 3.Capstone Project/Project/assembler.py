import sys
import re

PREDEFINED = {
    "SP": 0, "LCL": 1, "ARG": 2, "THIS": 3, "THAT": 4,
    "SCREEN": 16384, "KBD": 24576
}

for i in range(16):
    PREDEFINED[f"R{i}"] = i

DEST = {
    "": "000", "M": "001", "D": "010", "MD": "011",
    "A": "100", "AM": "101", "AD": "110", "AMD": "111"
}

JUMP = {
    "": "000", "JGT": "001", "JEQ": "010", "JGE": "011",
    "JLT": "100", "JNE": "101", "JLE": "110", "JMP": "111"
}

COMP = {
    "0": "0101010", "1": "0111111", "-1": "0111010",
    "D": "0001100", "A": "0110000", "M": "1110000",
    "!D": "0001101", "!A": "0110001", "!M": "1110001",
    "-D": "0001111", "-A": "0110011", "-M": "1110011",
    "D+1": "0011111", "A+1": "0110111", "M+1": "1110111",
    "D-1": "0001110", "A-1": "0110010", "M-1": "1110010",
    "D+A": "0000010", "D+M": "1000010",
    "D-A": "0010011", "D-M": "1010011",
    "A-D": "0000111", "M-D": "1000111",
    "D&A": "0000000", "D&M": "1000000",
    "D|A": "0010101", "D|M": "1010101"
}


def error(line, message):
    raise ValueError(f"Line {line}: {message}")


def assemble(filename):
    with open(filename, "r") as file:
        source = file.readlines()

    symbols = PREDEFINED.copy()
    instructions = []

    # First pass: remove comments and record labels
    rom_address = 0

    for line_number, raw in enumerate(source, 1):
        code = raw.split("//")[0].strip()

        if not code:
            continue

        if code.startswith("(") and code.endswith(")"):
            label = code[1:-1].strip()

            if not re.fullmatch(r"[A-Za-z_.$:][A-Za-z0-9_.$:]*", label):
                error(line_number, "invalid label")

            if label in symbols:
                error(line_number, f"duplicate or reserved label '{label}'")

            symbols[label] = rom_address
        else:
            instructions.append((code, line_number))
            rom_address += 1

    # Second pass: convert instructions to binary
    next_variable = 16
    output = []

    for code, line_number in instructions:

        # A-instruction
        if code.startswith("@"):
            value = code[1:].strip()

            if not value:
                error(line_number, "missing A-instruction value")

            if value.isdigit():
                address = int(value)
            else:
                if not re.fullmatch(r"[A-Za-z_.$:][A-Za-z0-9_.$:]*", value):
                    error(line_number, "invalid symbol")

                if value not in symbols:
                    symbols[value] = next_variable
                    next_variable += 1

                address = symbols[value]

            if not 0 <= address <= 32767:
                error(line_number, "address must be between 0 and 32767")

            output.append(format(address, "016b"))

        # C-instruction
        else:
            try:
                if code.count("=") > 1 or code.count(";") > 1:
                    error(line_number, "invalid C-instruction")

                if ";" in code:
                    left, jump = code.split(";")
                else:
                    left, jump = code, ""

                if "=" in left:
                    dest, comp = left.split("=")
                else:
                    dest, comp = "", left

                dest = dest.strip()
                comp = comp.strip()
                jump = jump.strip()

                if dest not in DEST:
                    error(line_number, "invalid destination")

                if comp not in COMP:
                    error(line_number, "invalid computation")

                if jump not in JUMP:
                    error(line_number, "invalid jump")

                binary = "111" + COMP[comp] + DEST[dest] + JUMP[jump]
                output.append(binary)

            except ValueError:
                raise
            except Exception:
                error(line_number, "invalid instruction")

    output_file = filename.rsplit(".", 1)[0] + ".hack"

    with open(output_file, "w") as file:
        file.write("\n".join(output) + "\n")

    print("Assembly successful!")
    print("Output file:", output_file)
    print("Instructions:", len(output))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python assembler.py filename.asm")
    else:
        try:
            assemble(sys.argv[1])
        except (ValueError, OSError) as e:
            print(e)