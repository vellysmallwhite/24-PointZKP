pragma circom 2.0.0;

template ExpressionVerifier() {
    signal input a;
    signal input b;
    signal input c;
    signal input e;
    signal input f;
    signal output isCorrect;

    // Step 1: Compute a + b
    signal sum;
    sum <== a + b;

    // Step 2: Check if c is not zero
    signal cInverse;
    cInverse <-- 1 / c;
    signal cCheck;
    cCheck <== c * cInverse - 1;
    cCheck === 0;

    // Step 3: Compute (a + b)/c
    signal divResult;
    divResult <== sum * cInverse;

    // Step 4: Compute ((a + b)/c) * e
    signal productResult;
    productResult <== divResult * e;

    // Step 5: Compare productResult with f
    signal diff;
    diff <== productResult - f;

    // Step 6: Check if diff is zero
    signal diffInverse;
    diffInverse <-- diff != 0 ? 1/diff : 0;
    signal diffCheck;
    diffCheck <== diff * diffInverse;

    // isCorrect will be 1 if diff is 0, and 0 otherwise
    isCorrect <== 1 - diffCheck;
}

component main = ExpressionVerifier();