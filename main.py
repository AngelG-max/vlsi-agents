import os, re, subprocess, ollama

MODEL = "qwen2.5-coder:3b"

def agent(role, task):
    r = ollama.chat(model=MODEL, messages=[
        {"role": "system", "content": role},
        {"role": "user", "content": task}])
    text = r["message"]["content"]
    m = re.search(r"```(?:\w+)?\s*\n(.*?)```", text, re.S)
    return (m.group(1) if m else text).strip()

def save(path, code):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(code + "\n")

def simulate():
    if os.path.exists("sim.out"):
        os.remove("sim.out")
    c = subprocess.run(["iverilog", "-o", "sim.out",
        "rtl/design.v", "tb/design_tb.v"],
        capture_output=True, text=True)
    if c.returncode != 0:
        return False, c.stdout + c.stderr
    r = subprocess.run(["vvp", "sim.out"],
        capture_output=True, text=True)
    out = r.stdout + r.stderr
    return ("ALL TESTS PASSED" in out and "FAIL" not in out), out

DESIGNER = ("You are a Verilog designer. Write ONE module named chip "
    "in plain Verilog-2001, no SystemVerilog. Use assign statements "
    "for combinational logic. Never assign a reg outside an always "
    "block. Output only code in one code block.")
TESTER = ("You are a Verilog verification engineer. Write ONE short "
    "testbench module named chip_tb that instantiates the module "
    "named chip. Declare inputs as reg and outputs as wire. Use an "
    "initial block with a few test cases, each checked with if. If "
    "every check passes, print exactly ALL TESTS PASSED, otherwise "
    "print FAIL. End with $finish. Plain Verilog-2001. Output only "
    "code in one code block.")
FIX_RTL = ("You fix Verilog. You get a design, its testbench and the "
    "error output. Return the full corrected design, module named "
    "chip. Do not change the testbench. Output only code.")
FIX_TB = ("You fix Verilog testbenches. You get a design, its "
    "testbench and the error output. Return the full corrected "
    "testbench, module named chip_tb, which prints exactly ALL "
    "TESTS PASSED when all checks pass. Do not change the design. "
    "Output only code.")

spec = input("What chip do you want? ")

print("Designer is working...")
rtl = agent(DESIGNER, spec)
save("rtl/design.v", rtl)

print("Tester is working...")
tb = agent(TESTER, "Spec: " + spec + "\n\nDesign:\n" + rtl)
save("tb/design_tb.v", tb)

for attempt in range(1, 7):
    ok, out = simulate()
    print("Attempt", attempt, "->", "PASS" if ok else "FAIL")
    print(out[:600])
    if ok:
        break
    fix_rtl = "rtl/" in out
    fix_tb = "tb/" in out
    if not fix_rtl and not fix_tb:
        fix_rtl = attempt % 2 == 1
        fix_tb = not fix_rtl
    if fix_rtl:
        print("Fixer is repairing the design...")
        rtl = agent(FIX_RTL, "Design:\n" + rtl + "\n\nTestbench:\n"
            + tb + "\n\nErrors:\n" + out)
        save("rtl/design.v", rtl)
    if fix_tb:
        print("Fixer is repairing the testbench...")
        tb = agent(FIX_TB, "Design:\n" + rtl + "\n\nTestbench:\n"
            + tb + "\n\nErrors:\n" + out)
        save("tb/design_tb.v", tb)
else:
    print("Gave up. Run it again and the agents will try fresh.")