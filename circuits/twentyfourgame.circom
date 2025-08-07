pragma circom 2.0.0;

template DivisionVerifier() {
    // 公共输入：a 和 c
    signal input a;  // 公共：被除数
    signal input c;  // 公共：商

    // 私有输入：b 和它的模逆 inv_b
    signal input b;     // 私有：除数
    signal input inv_b; // 私有：b 的模逆元

    // 约束 1: 确保 inv_b 是 b 的模逆元。
    // 这个约束也隐式地保证了 b != 0，因为 0 没有模逆元。
    inv_b * b === 1;

    // 约束 2: 验证 a / b == c，通过 a * inv_b == c 来实现。
    a * inv_b === c;
}

// 主组件，将 a 和 c 声明为公共输入
component main {public [a, c]} = DivisionVerifier();