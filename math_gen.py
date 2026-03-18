import requests
import re
import matplotlib.pyplot as plt
from sympy import sympify
import os

def generate_problems(count=3):
    prompt = f"""
[Order]
Generate 1 high school math equations.
Output format:
equations: [equation]
solution: [solution]
---

[Rule]
1. No explanation.
2. No comments.
3. Use plain text or simple LaTeX.
4. Each problem must follow the format strictly.
"""
    try:
        res = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "deepseek-r1:8b",
                "prompt": prompt,
                "stream": False
            },
            timeout=60
        )
        print(res.json()["response"])
        return res.json()["response"]
    except Exception as e:
        print(f"Ollama connection failed, using dummy data: {e}")
        return "equations: 2x + 5 = 15\nsolution: x = 5\n---"

def latex_to_png(latex_str, filename):
    # \( ... \), \[ ... \], $ ... $ 등 LaTeX 구분자 제거
    clean_latex = latex_str.replace(r"\(", "").replace(r"\)", "").replace(r"\[", "").replace(r"\]", "").replace("$", "").strip()
        
    plt.figure(figsize=(6, 2))
    plt.text(0.5, 0.5, f"${clean_latex}$", size=20, ha='center', va='center')
    plt.axis('off')
    plt.savefig(filename, bbox_inches='tight', pad_inches=0.1)
    plt.close()
    print(f"Saved: {filename}")


def verify_answer(problem_latex, answer_latex):
    try:
        # LaTeX 구분자 제거
        def clean_latex_delimiters(s):
            return s.replace(r"\(", "").replace(r"\)", "").replace(r"\[", "").replace(r"\]", "").replace("$", "").strip()

        problem_latex = clean_latex_delimiters(problem_latex)
        answer_latex = clean_latex_delimiters(answer_latex)

        # SymPy parsing of LaTeX is very strict.
        # For demonstration, we use a simpler verification for standard equations.
        if "=" in problem_latex and "=" in answer_latex:
            # simple x + 2 = 5 -> x + 2 - (5)
            parts = problem_latex.split("=")
            if len(parts) != 2:
                return "Verification: Problem format too complex"
            lhs, rhs = parts
            
            # 2x -> 2*x
            lhs_clean = re.sub(r'(\d)([a-zA-Z])', r'\1*\2', lhs.replace(" ", ""))
            rhs_clean = re.sub(r'(\d)([a-zA-Z])', r'\1*\2', rhs.replace(" ", ""))
            expr = sympify(lhs_clean) - sympify(rhs_clean)
            
            # Extract final answer if multiple exist (e.g. 2x=10, x=5)
            ans_parts = re.split(r'[,\n]', answer_latex)
            final_ans = ans_parts[-1].strip()
            
            if "=" in final_ans:
                ans_lhs, ans_rhs = final_ans.split("=")
                ans_lhs_clean = re.sub(r'(\d)([a-zA-Z])', r'\1*\2', ans_lhs.replace(" ", ""))
                ans_rhs_clean = re.sub(r'(\d)([a-zA-Z])', r'\1*\2', ans_rhs.replace(" ", ""))
                var = sympify(ans_lhs_clean)
                val = sympify(ans_rhs_clean)
                
                result = expr.subs(var, val)
                if result == 0:
                    return "Verified: Correct"
                else:
                    return f"Verified: Incorrect (Result: {result})"
        
        return "Verification: Complex format, manual check suggested"
    except Exception as e:
        return f"Verification: Could not verify ({e})"

def parse_response(response):
    problems = []
    blocks = response.split("---")
    for block in blocks:
        if "equations:" in block and "solution:" in block:
            prob = re.search(r"equations:(.*?)solution:", block, re.S)
            ans = re.search(r"solution:(.*)", block, re.S)
            if prob and ans:
                problems.append({
                    "problem": prob.group(1).strip(),
                    "answer": ans.group(1).strip()
                })
    return problems

if __name__ == "__main__":
    print("Simulating problem generation for demonstration...")
    # 시뮬레이션을 위해 더미 데이터를 사용하도록 수정된 generate_problems를 호출합니다.
    # 사용자는 실제 Ollama 서버 환경에서 timeout을 조절하여 사용할 수 있습니다.
    
    problems = parse_response(generate_problems(1))
    
    if not os.path.exists("output"):
        os.makedirs("output")
        
    for i, p in enumerate(problems):
        print(f"Processing Problem {i+1}...")
        # 렌더링
        latex_to_png(p["problem"], f"output/problem_{i+1}.png")
        latex_to_png(p["answer"], f"output/answer_{i+1}.png")
        # 검증 (Placeholder)
        v_res = verify_answer(p["problem"], p["answer"])
        print(f"Verification: {v_res}")
