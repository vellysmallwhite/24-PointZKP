pragma circom 2.0.0;

include "circomlib/circuits/comparators.circom";
include "circomlib/circuits/mux1.circom";
include "circomlib/circuits/bitify.circom";
include "circomlib/circuits/poseidon.circom";

template Mux(n) {
    signal input s[n];
    signal input c[n];
    signal output out;

    // 验证s是one-hot向量（每个元素都是0或1）
    for (var i = 0; i < n; i++) {
        s[i] * (s[i] - 1) === 0;
    }
    
    // 验证恰好有一个元素为1（累加约束）
    var sum_s = 0;
    for (var i = 0; i < n; i++) {
        sum_s += s[i];
    }
    sum_s === 1;

    // 简化的选择逻辑 - 手动处理特定大小
    if (n == 4) {
        // 为4选1选择器创建中间信号
        signal term[4];
        for (var i = 0; i < 4; i++) {
            term[i] <== s[i] * c[i];
        }
        
        // 分两步相加以保持二次约束
        signal sum1 <== term[0] + term[1];
        signal sum2 <== term[2] + term[3];
        out <== sum1 + sum2;
    } else if (n == 5) {
        // 为5选1选择器创建中间信号
        signal term[5];
        for (var i = 0; i < 5; i++) {
            term[i] <== s[i] * c[i];
        }
        
        // 分组相加
        signal sum1 <== term[0] + term[1];
        signal sum2 <== term[2] + term[3];
        signal sum3 <== sum1 + sum2;
        out <== sum3 + term[4];
    }
}

template IsPermutation(n) {
    signal input a[n];
    signal input b[n];

    component hasher = Poseidon(2 * n);
    for (var i = 0; i < n; i++) {
        hasher.inputs[i] <== a[i];
        hasher.inputs[i + n] <== b[i];
    }
    signal r <== hasher.out;

    // 计算多项式 - 避免循环累乘
    signal pa_terms[n];
    signal pb_terms[n];
    for (var i = 0; i < n; i++) {
        pa_terms[i] <== r - a[i];
        pb_terms[i] <== r - b[i];
    }
    
    // 手动展开4个元素的乘积
    signal pa_temp1 <== pa_terms[0] * pa_terms[1];
    signal pa_temp2 <== pa_terms[2] * pa_terms[3];
    signal p_a <== pa_temp1 * pa_temp2;
    
    signal pb_temp1 <== pb_terms[0] * pb_terms[1];
    signal pb_temp2 <== pb_terms[2] * pb_terms[3];
    signal p_b <== pb_temp1 * pb_temp2;

    p_a === p_b;
}

template ApplyOp() {
    signal input left;
    signal input right;
    signal input op;
    signal input inv_b;
    signal output res;

    signal add_r <== left + right;
    signal sub_r <== left - right;
    signal mul_r <== left * right;
    signal div_r <== left * inv_b;

    component op_eq[4];
    signal op_selector[4];
    for (var i = 0; i < 4; i++) {
        op_eq[i] = IsEqual();
        op_eq[i].in[0] <== op;
        op_eq[i].in[1] <== i;
        op_selector[i] <== op_eq[i].out;
    }

    signal candidates[4];
    candidates[0] <== add_r;
    candidates[1] <== sub_r;
    candidates[2] <== mul_r;
    candidates[3] <== div_r;

    component result_mux = Mux(4);
    for (var i = 0; i < 4; i++) {
        result_mux.s[i] <== op_selector[i];
        result_mux.c[i] <== candidates[i];
    }
    res <== result_mux.out;

    // 简化的除法约束 - 避免三次约束
    signal is_div <== op_selector[3];
    component nz = IsZero();
    nz.in <== right;
    signal is_nonzero <== 1 - nz.out;

    // 除法安全约束
    // 1. 除法时除数不能为0
    is_div * nz.out === 0;
    
    // 2. 当是除法且right非零时，验证inv_b * right = 1
    signal temp1 <== inv_b * right;
    signal should_be_one <== is_div * is_nonzero;
    should_be_one * (temp1 - 1) === 0;
    
    // 3. 非除法时强制inv_b为0
    (1 - is_div) * inv_b === 0;
}

template TwentyFourPoint_Final() {
    signal input nums[4];
    signal input target;

    // 私有输入（在main组件中声明为private）
    signal input perm[4];
    signal input ops[3];
    signal input struct_type;
    signal input invs[15];

    signal expected_perm[4];
    expected_perm[0] <== 0;
    expected_perm[1] <== 1;
    expected_perm[2] <== 2;
    expected_perm[3] <== 3;
    component perm_check = IsPermutation(4);
    for (var i = 0; i < 4; i++) {
        perm_check.a[i] <== perm[i];
        perm_check.b[i] <== expected_perm[i];
    }

    component ops_range_check[3];
    for (var i = 0; i < 3; i++) {
        ops_range_check[i] = Num2Bits(2);
        ops_range_check[i].in <== ops[i];
    }

    component struct_range_check = Num2Bits(3);
    struct_range_check.in <== struct_type;

    signal l[4];
    component p_mux[4];
    component p_eq[4][4];
    
    for (var i = 0; i < 4; i++) {
        p_mux[i] = Mux(4);
        for (var j = 0; j < 4; j++) {
            p_eq[i][j] = IsEqual();
            p_eq[i][j].in[0] <== perm[i];
            p_eq[i][j].in[1] <== j;
            p_mux[i].s[j] <== p_eq[i][j].out;
            p_mux[i].c[j] <== nums[j];
        }
        l[i] <== p_mux[i].out;
    }
    
    component l_is_perm_nums = IsPermutation(4);
    for(var i=0; i<4; i++) {
        l_is_perm_nums.a[i] <== l[i];
        l_is_perm_nums.b[i] <== nums[i];
    }

    signal final_res[5];
    var inv_idx = 0;

    component op0_0 = ApplyOp(); op0_0.left <== l[0]; op0_0.right <== l[1]; op0_0.op <== ops[0]; op0_0.inv_b <== invs[inv_idx]; inv_idx++;
    component op0_1 = ApplyOp(); op0_1.left <== op0_0.res; op0_1.right <== l[2]; op0_1.op <== ops[1]; op0_1.inv_b <== invs[inv_idx]; inv_idx++;
    component op0_2 = ApplyOp(); op0_2.left <== op0_1.res; op0_2.right <== l[3]; op0_2.op <== ops[2]; op0_2.inv_b <== invs[inv_idx]; inv_idx++;
    final_res[0] <== op0_2.res;

    component op1_0 = ApplyOp(); op1_0.left <== l[0]; op1_0.right <== l[1]; op1_0.op <== ops[0]; op1_0.inv_b <== invs[inv_idx]; inv_idx++;
    component op1_2 = ApplyOp(); op1_2.left <== l[2]; op1_2.right <== l[3]; op1_2.op <== ops[2]; op1_2.inv_b <== invs[inv_idx]; inv_idx++;
    component op1_1 = ApplyOp(); op1_1.left <== op1_0.res; op1_1.right <== op1_2.res; op1_1.op <== ops[1]; op1_1.inv_b <== invs[inv_idx]; inv_idx++;
    final_res[1] <== op1_1.res;

    component op2_1 = ApplyOp(); op2_1.left <== l[1]; op2_1.right <== l[2]; op2_1.op <== ops[1]; op2_1.inv_b <== invs[inv_idx]; inv_idx++;
    component op2_2 = ApplyOp(); op2_2.left <== op2_1.res; op2_2.right <== l[3]; op2_2.op <== ops[2]; op2_2.inv_b <== invs[inv_idx]; inv_idx++;
    component op2_0 = ApplyOp(); op2_0.left <== l[0]; op2_0.right <== op2_2.res; op2_0.op <== ops[0]; op2_0.inv_b <== invs[inv_idx]; inv_idx++;
    final_res[2] <== op2_0.res;

    component op3_2 = ApplyOp(); op3_2.left <== l[2]; op3_2.right <== l[3]; op3_2.op <== ops[2]; op3_2.inv_b <== invs[inv_idx]; inv_idx++;
    component op3_1 = ApplyOp(); op3_1.left <== l[1]; op3_1.right <== op3_2.res; op3_1.op <== ops[1]; op3_1.inv_b <== invs[inv_idx]; inv_idx++;
    component op3_0 = ApplyOp(); op3_0.left <== l[0]; op3_0.right <== op3_1.res; op3_0.op <== ops[0]; op3_0.inv_b <== invs[inv_idx]; inv_idx++;
    final_res[3] <== op3_0.res;

    component op4_1 = ApplyOp(); op4_1.left <== l[1]; op4_1.right <== l[2]; op4_1.op <== ops[1]; op4_1.inv_b <== invs[inv_idx]; inv_idx++;
    component op4_0 = ApplyOp(); op4_0.left <== l[0]; op4_0.right <== op4_1.res; op4_0.op <== ops[0]; op4_0.inv_b <== invs[inv_idx]; inv_idx++;
    component op4_2 = ApplyOp(); op4_2.left <== op4_0.res; op4_2.right <== l[3]; op4_2.op <== ops[2]; op4_2.inv_b <== invs[inv_idx]; inv_idx++;
    final_res[4] <== op4_2.res;

    component struct_mux = Mux(5);
    component s_eq[5];
    for (var i = 0; i < 5; i++) {
        s_eq[i] = IsEqual();
        s_eq[i].in[0] <== struct_type;
        s_eq[i].in[1] <== i;
        struct_mux.s[i] <== s_eq[i].out;
        struct_mux.c[i] <== final_res[i];
    }
    
    struct_mux.out === target;
}

component main {public [nums, target]} = TwentyFourPoint_Final();
