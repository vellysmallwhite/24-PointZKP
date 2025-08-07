#!/usr/bin/env python3

# BN128 curve subgroup order
r = 21888242871839275222246405745257275088548364400416034343698204186575808495617

# Extended Euclidean Algorithm to find modular inverse
def extended_gcd(a, b):
    if a == 0:
        return b, 0, 1
    gcd, x1, y1 = extended_gcd(b % a, a)
    x = y1 - (b // a) * x1
    y = x1
    return gcd, x, y

def mod_inverse(a, m):
    gcd, x, y = extended_gcd(a, m)
    if gcd != 1:
        raise Exception('Modular inverse does not exist')
    return (x % m + m) % m

# Calculate inverse of 4 mod r
b = 4
inv_b = mod_inverse(b, r)

print(f"b = {b}")
print(f"r = {r}")
print(f"inv_b = {inv_b}")
print(f"Verification: (b * inv_b) mod r = {(b * inv_b) % r}") 