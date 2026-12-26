"""Exact risk-difference range for independently unresolved binary orders.
No patient data, dependencies or input/output files. Run as a self-check.
"""
from fractions import Fraction


def bounds(n_a, d_a, n_b, d_b, m_pos, m_neg):
    numbers = (n_a, d_a, n_b, d_b, m_pos, m_neg)
    if any(type(n) is not int or n < 0 for n in numbers):
        raise ValueError("Counts must be nonnegative integers")
    if not n_a or not n_b or d_a > n_a or d_b > n_b:
        raise ValueError("Both definite-order groups must be nonempty; positives cannot exceed group sizes")
    low = Fraction(d_a, n_a + m_neg) - Fraction(d_b + m_pos, n_b + m_pos)
    high = Fraction(d_a + m_pos, n_a + m_pos) - Fraction(d_b, n_b + m_neg)
    return low, high


def exhaustive_check(max_count=5):
    tested = 0
    for n_a in range(1, max_count+1):
        for n_b in range(1, max_count+1):
            for d_a in range(n_a+1):
                for d_b in range(n_b+1):
                    for m_pos in range(max_count+1):
                        for m_neg in range(max_count+1):
                            possible = [
                                Fraction(d_a+x, n_a+x+y)
                                - Fraction(d_b+m_pos-x, n_b+m_pos-x+m_neg-y)
                                for x in range(m_pos+1)
                                for y in range(m_neg+1)
                            ]
                            assert bounds(n_a,d_a,n_b,d_b,m_pos,m_neg) == (min(possible),max(possible))
                            tested += 1
    return tested


if __name__ == "__main__":
    print("Exact agreement with exhaustive enumeration:", exhaustive_check(), "integer configurations")
    assert bounds(10,3,10,2,0,0) == (Fraction(1,10),Fraction(1,10))
    assert bounds(10,3,10,2,2,3) == (Fraction(3,13)-Fraction(4,12), Fraction(5,12)-Fraction(2,13))
    for args in [(0,0,1,0,0,0),(1,2,1,0,0,0),(1,0,1,0,-1,0),(1,0,1,0,True,0)]:
        try:
            bounds(*args)
        except ValueError:
            pass
        else:
            raise AssertionError("Invalid counts were accepted")
    print("Edge checks passed; this validates algebra, not clinical assumptions.")
