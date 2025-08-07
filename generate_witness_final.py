#!/usr/bin/env python3
import itertools
import json
import subprocess
from pathlib import Path

# Circom BN254 域的素数
P = 21888242871839275222246405745257275088548364400416034343698204186575808495617

def mod_inverse(n):
    """计算 n 在模 P 下的乘法逆元"""
    if n == 0:
        return 0  # 除数为0时返回0作为占位符
    return pow(n, P - 2, P)

def safe_divide(a, b):
    """安全除法，确保结果是整数"""
    if b == 0:
        return None  # 除数为0，无效操作
    if a % b != 0:
        return None  # 结果不是整数，跳过
    return a // b

def apply_operation(a, b, op):
    """执行运算，确保结果是整数"""
    if op == 0:  # 加法
        return a + b
    elif op == 1:  # 减法
        return a - b
    elif op == 2:  # 乘法
        return a * b
    elif op == 3:  # 除法
        return safe_divide(a, b)
    return None

def solve_24_with_steps(nums, target=24):
    """
    寻找一个24点游戏的解，确保所有中间结果都是整数
    """
    op_symbols = ['+', '-', '*', '/']
    
    # 遍历所有数字排列
    for p_indices in itertools.permutations(range(4)):
        perm_nums = [nums[i] for i in p_indices]
        
        # 遍历所有操作符组合
        for op_indices in itertools.product(range(4), repeat=3):
            a, b, c, d = perm_nums
            op1, op2, op3 = op_indices
            
            # 结构 0: (((a op1 b) op2 c) op3 d)
            try:
                step1 = apply_operation(a, b, op1)
                if step1 is None: continue
                step2 = apply_operation(step1, c, op2)
                if step2 is None: continue
                result = apply_operation(step2, d, op3)
                if result == target:
                    return {
                        "perm": list(p_indices), 
                        "ops": list(op_indices), 
                        "struct_type": 0,
                        "solution_str": f"((({a} {op_symbols[op1]} {b}) {op_symbols[op2]} {c}) {op_symbols[op3]} {d}) = {target}",
                        "operands": [(a, b), (step1, c), (step2, d)]
                    }
            except: continue

            # 结构 1: ((a op1 b) op2 (c op3 d))
            try:
                left = apply_operation(a, b, op1)
                if left is None: continue
                right = apply_operation(c, d, op3)
                if right is None: continue
                result = apply_operation(left, right, op2)
                if result == target:
                    return {
                        "perm": list(p_indices), 
                        "ops": list(op_indices), 
                        "struct_type": 1,
                        "solution_str": f"(({a} {op_symbols[op1]} {b}) {op_symbols[op2]} ({c} {op_symbols[op3]} {d})) = {target}",
                        "operands": [(a, b), (c, d), (left, right)]
                    }
            except: continue

            # 结构 2: (a op1 ((b op2 c) op3 d))
            try:
                step1 = apply_operation(b, c, op2)
                if step1 is None: continue
                step2 = apply_operation(step1, d, op3)
                if step2 is None: continue
                result = apply_operation(a, step2, op1)
                if result == target:
                    return {
                        "perm": list(p_indices), 
                        "ops": list(op_indices), 
                        "struct_type": 2,
                        "solution_str": f"({a} {op_symbols[op1]} (({b} {op_symbols[op2]} {c}) {op_symbols[op3]} {d})) = {target}",
                        "operands": [(b, c), (step1, d), (a, step2)]
                    }
            except: continue

            # 结构 3: (a op1 (b op2 (c op3 d)))
            try:
                step1 = apply_operation(c, d, op3)
                if step1 is None: continue
                step2 = apply_operation(b, step1, op2)
                if step2 is None: continue
                result = apply_operation(a, step2, op1)
                if result == target:
                    return {
                        "perm": list(p_indices), 
                        "ops": list(op_indices), 
                        "struct_type": 3,
                        "solution_str": f"({a} {op_symbols[op1]} ({b} {op_symbols[op2]} ({c} {op_symbols[3]} {d}))) = {target}",
                        "operands": [(c, d), (b, step1), (a, step2)]
                    }
            except: continue

            # 结构 4: ((a op1 (b op2 c)) op3 d)
            try:
                step1 = apply_operation(b, c, op2)
                if step1 is None: continue
                step2 = apply_operation(a, step1, op1)
                if step2 is None: continue
                result = apply_operation(step2, d, op3)
                if result == target:
                    return {
                        "perm": list(p_indices), 
                        "ops": list(op_indices), 
                        "struct_type": 4,
                        "solution_str": f"(({a} {op_symbols[op1]} ({b} {op_symbols[op2]} {c})) {op_symbols[op3]} {d}) = {target}",
                        "operands": [(b, c), (a, step1), (step2, d)]
                    }
            except: continue
            
    return None

def calculate_inverses_correct(nums, solution):
    """
    根据电路结构正确计算invs数组。
    电路中有15个ApplyOp组件，按顺序为每种结构分配3个逆元。
    """
    invs = [0] * 15
    if not solution:
        return invs

    perm = solution["perm"]
    ops = solution["ops"]
    struct_type = solution["struct_type"]
    operands = solution["operands"]
    
    # 重新排列的数字
    l = [nums[i] for i in perm]
    a, b, c, d = l
    
    # 计算每种结构需要的逆元
    # 结构0: op0_0(l[0], l[1]), op0_1(res, l[2]), op0_2(res, l[3])
    # invs[0], invs[1], invs[2]
    if ops[0] == 3: invs[0] = mod_inverse(b)  # l[0] / l[1]
    if ops[1] == 3: invs[1] = mod_inverse(c)  # res / l[2]  
    if ops[2] == 3: invs[2] = mod_inverse(d)  # res / l[3]
    
    # 结构1: op1_0(l[0], l[1]), op1_2(l[2], l[3]), op1_1(res1, res2)
    # invs[3], invs[4], invs[5]
    if ops[0] == 3: invs[3] = mod_inverse(b)  # l[0] / l[1]
    if ops[2] == 3: invs[4] = mod_inverse(d)  # l[2] / l[3]
    if ops[1] == 3:  # res1 / res2
        # 需要计算res2
        if ops[2] == 3:
            res2 = c // d  # 整数除法
        elif ops[2] == 2:
            res2 = c * d
        elif ops[2] == 1:
            res2 = c - d
        else:  # ops[2] == 0
            res2 = c + d
        invs[5] = mod_inverse(res2)
    
    # 结构2: op2_1(l[1], l[2]), op2_2(res, l[3]), op2_0(l[0], res)
    # invs[6], invs[7], invs[8]
    if ops[1] == 3: invs[6] = mod_inverse(c)  # l[1] / l[2]
    if ops[2] == 3: invs[7] = mod_inverse(d)  # res / l[3]
    if ops[0] == 3:  # l[0] / res
        # 需要计算最终的res
        step1 = apply_operation(b, c, ops[1])
        step2 = apply_operation(step1, d, ops[2])
        invs[8] = mod_inverse(step2)
    
    # 结构3: op3_2(l[2], l[3]), op3_1(l[1], res), op3_0(l[0], res)
    # invs[9], invs[10], invs[11]
    if ops[2] == 3: invs[9] = mod_inverse(d)   # l[2] / l[3]
    if ops[1] == 3:  # l[1] / res1
        step1 = apply_operation(c, d, ops[2])
        invs[10] = mod_inverse(step1)
    if ops[0] == 3:  # l[0] / res2
        step1 = apply_operation(c, d, ops[2])
        step2 = apply_operation(b, step1, ops[1])
        invs[11] = mod_inverse(step2)
    
    # 结构4: op4_1(l[1], l[2]), op4_0(l[0], res), op4_2(res, l[3])
    # invs[12], invs[13], invs[14]
    if ops[1] == 3: invs[12] = mod_inverse(c)  # l[1] / l[2]
    if ops[0] == 3:  # l[0] / res1
        step1 = apply_operation(b, c, ops[1])
        invs[13] = mod_inverse(step1)
    if ops[2] == 3: invs[14] = mod_inverse(d)  # res / l[3]
    
    return invs

def generate_witness(nums, target):
    """
    主函数：找到解并生成 input.json 文件
    """
    print(f"🔍 寻找 {nums} -> {target} 的解...")
    solution = solve_24_with_steps(nums, target)
    
    if not solution:
        print("❌ 未找到解")
        return False

    print(f"✅ 找到解: {solution['solution_str']}")
    print(f"   排列: {solution['perm']}")
    print(f"   运算符: {solution['ops']} (0:+, 1:-, 2:*, 3:/)")
    print(f"   结构类型: {solution['struct_type']}")

    invs = calculate_inverses_correct(nums, solution)
    
    # 打印非零逆元用于调试
    non_zero_invs = [(i, inv) for i, inv in enumerate(invs) if inv != 0]
    if non_zero_invs:
        print(f"   非零逆元: {non_zero_invs}")

    witness = {
        "nums": [str(n) for n in nums],
        "target": str(target),
        "perm": [str(p) for p in solution["perm"]],
        "ops": [str(o) for o in solution["ops"]],
        "struct_type": str(solution["struct_type"]),
        "invs": [str(i) for i in invs]
    }

    with open("input.json", "w") as f:
        json.dump(witness, f, indent=2)
    
    print("📝 input.json 文件生成成功")
    return True

# 新增：测试函数

def run_tests():
    print("🧪 开始运行测试...")
    wasm_path = Path("build/twentyfourgame1_js/twentyfourgame1.wasm")
    gen_path = Path("build/twentyfourgame1_js/generate_witness.js")
    if not wasm_path.exists() or not gen_path.exists():
        print("⚠️ 未找到 wasm 或 generate_witness.js，请先编译电路: circom circuits/twentyfourgame1.circom --wasm -l node_modules --output build")
        return

    tests = [
        ([1, 2, 3, 4], 24, "witness_case1.wtns"),
        ([9, 3, 8, 1], 24, "witness_case2.wtns"),
    ]

    for nums, target, out_wtns in tests:
        print("\n----------------------------------------")
        print(f"测试用例: nums={nums}, target={target}")
        ok = generate_witness(nums, target)
        if not ok:
            print("❌ 生成输入失败，跳过该用例")
            continue

        # 验证 input.json 中 invs 长度
        with open("input.json", "r") as f:
            data = json.load(f)
        invs = data.get("invs", [])
        print(f"invs 长度: {len(invs)} (应为 15)")
        non_zero = [(i, invs[i]) for i in range(len(invs)) if int(invs[i]) != 0]
        print(f"非零 invs 索引: {[i for i,_ in non_zero]}")
        if len(invs) != 15:
            print("❌ invs 数组长度不为 15")
            continue

        # 调用节点生成见证
        cmd = ["node", str(gen_path), str(wasm_path), "input.json", out_wtns]
        print("运行:", " ".join(cmd))
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode == 0:
            print(f"✅ 见证生成成功 -> {out_wtns}")
        else:
            print("❌ 见证生成失败")
            print(res.stderr or res.stdout)

if __name__ == "__main__":
    print("🎯 24点游戏见证生成器（最终版）")
    print("=" * 50)
    
    # 运行测试
    run_tests() 