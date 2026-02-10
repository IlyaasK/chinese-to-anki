from hanzipy.decomposer import HanziDecomposer

def test_decomp():
    decomposer = HanziDecomposer()
    chars = ['大', '哥', '好', '吗']
    for char in chars:
        print(f"--- {char} ---")
        res = decomposer.decompose(char)
        print(res)

if __name__ == "__main__":
    test_decomp()
