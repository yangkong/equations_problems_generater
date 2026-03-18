# Math Problem Generator (`math_gen.py`)

고등학교 수학 문제를 LLM(Ollama)을 통해 자동으로 생성하고, 이를 이미지화(LaTeX to PNG) 및 정답 검증(SymPy)까지 수행하는 파이썬 스크립트입니다.

## 주요 기능

1.  **수학 문제 자동 생성**: Ollama API와 `deepseek-r1:8b` 모델을 사용하여 고등학교 수준의 수학 방정식을 생성합니다.
2.  **LaTeX to PNG 변환**: 생성된 문제와 정답(LaTeX 형식)을 `matplotlib`을 사용하여 읽기 쉬운 PNG 이미지 파일로 변환합니다.
3.  **정답 자동 검증**: `sympy` 라이브러리를 활용하여 생성된 문제와 정답이 수학적으로 일치하는지 검증합니다. (현재 단순 일차/이차 방정식 지원)
4.  **장애 복구 로직 (Failover)**: Ollama 서버에 연결할 수 없거나 응답이 지연될 경우(Timeout: 5초), 사전 정의된 더미 데이터를 사용하여 전체 프로세스가 중단 없이 실행되도록 설계되었습니다.
5.  **LaTeX 구분자 자동 처리**: LLM이 반환하는 다양한 LaTeX 구분자(`\( \)`, `\[ \]`, `$ $` 등)를 자동으로 제거하고 `matplotlib` 렌더링 규격에 맞춰 전처리합니다.

## 설치 및 요구사항

### 1. Python 패키지 설치
다음 라이브러리가 필요합니다:
```bash
pip install requests matplotlib sympy
```

### 2. Ollama 설정 (로컬 LLM)
문제 생성을 위해 로컬에 Ollama가 설치되어 있어야 하며, `deepseek-r1:8b` 모델이 필요합니다.
```bash
ollama run deepseek-r1:8b
```
*참고: Ollama가 실행 중이지 않아도 스크립트는 더미 데이터로 동작을 확인(Simulation)할 수 있습니다.*

## 사용 방법

1.  스크립트를 실행합니다.
    ```bash
    python math_gen.py
    ```
2.  실행 결과:
    -   콘솔에 생성된 문제와 정답이 출력됩니다.
    -   `output/` 디렉토리에 `problem_1.png`, `answer_1.png` 등의 이미지 파일이 저장됩니다.
    -   스크립트 하단에 정답 검증 결과(`Verified: Correct` 등)가 표시됩니다.

## 파일 구조 및 주요 로직

-   `generate_problems(count)`: Ollama API 호출 및 문제 생성.
-   `latex_to_png(latex_str, filename)`: LaTeX 문자열을 PNG 파일로 렌더링.
-   `verify_answer(problem, answer)`: SymPy를 사용한 수식 비교 및 검증.
-   `parse_response(response)`: LLM 응답 텍스트에서 문제와 정답 블록을 파싱.
-   `output/`: 생성된 이미지가 저장되는 폴더.

## 문제 해결 (Troubleshooting)

-   **Ollama connection failed**: Ollama 서버가 11434 포트에서 실행 중인지 확인하세요. 실행 중이지 않으면 타임아웃 후 더미 데이터가 사용됩니다.
-   **LaTeX ParseException**: `matplotlib` 렌더링 중 오류가 발생하면 `math_gen.py` 내부의 `clean_latex_delimiters` 로직이 특수 기호를 제대로 제거하고 있는지 확인하세요.
