# MCP 계산기 서버

MCP(Model Context Protocol)를 사용한 간단한 계산기 및 유틸리티 도구 서버입니다.

## 기능

이 MCP 서버는 다음 5가지 도구를 제공합니다:

### 1. calculate
기본 수학 연산 (더하기, 빼기, 곱하기, 나누기)

**파라미터:**
- `operation`: "add", "subtract", "multiply", "divide"
- `a`: 첫 번째 숫자
- `b`: 두 번째 숫자

### 2. convert_temperature
섭씨와 화씨 온도 변환

**파라미터:**
- `value`: 변환할 온도 값
- `from`: "celsius" 또는 "fahrenheit"
- `to`: "celsius" 또는 "fahrenheit"

### 3. calculate_percentage
퍼센트 계산

**파라미터:**
- `value`: 기준 값
- `percentage`: 퍼센트 (예: 20은 20%)
- `operation`: "of" (의), "increase" (증가), "decrease" (감소)

### 4. convert_units
길이, 무게, 부피 단위 변환

**지원 단위:**
- 길이: km, m, cm, mile, yard, foot, inch
- 무게: kg, g, lb, oz
- 부피: l, ml, gal

**파라미터:**
- `value`: 변환할 값
- `from`: 현재 단위
- `to`: 변환할 단위

### 5. calculate_compound_interest
복리 이자 계산

**파라미터:**
- `principal`: 원금
- `rate`: 연이율 (예: 5는 5%)
- `time`: 기간 (년)
- `frequency`: 연간 복리 횟수 (옵션, 기본값 1)

## 설치

```bash
cd calculator
pip install -r requirements.txt
```

## 실행

```bash
python src/calculator_server.py
```

## MCP 클라이언트에서 사용하기

Claude Desktop 설정 파일에 다음을 추가하세요:

**Windows** (`%APPDATA%\Claude\claude_desktop_config.json`):
```json
{
  "mcpServers": {
    "calculator": {
      "command": "cmd",
      "args": [
        "/c",
        "python C:\\Users\\Dolphinnn\\VscodeProjects\\mcp_example\\calculator\\src\\calculator_server.py 2>> C:\\Users\\Dolphinnn\\VscodeProjects\\mcp_example\\calculator\\logs\\server.log"
      ]
    }
  }
}
```

또는 로그 없이 간단하게:
```json
{
  "mcpServers": {
    "calculator": {
      "command": "python",
      "args": ["C:\\Users\\Dolphinnn\\VscodeProjects\\mcp_example\\calculator\\src\\calculator_server.py"]
    }
  }
}
```

**macOS/Linux** (`~/Library/Application Support/Claude/claude_desktop_config.json`):
```json
{
  "mcpServers": {
    "calculator": {
      "command": "python3",
      "args": ["/path/to/calculator/src/calculator_server.py"]
    }
  }
}
```

## 로그 확인하기

로그를 파일로 저장하려면 설정에서 리다이렉션을 사용하세요:

```bash
# 로그 파일 실시간 모니터링 (PowerShell)
Get-Content C:\Users\Dolphinnn\VscodeProjects\mcp_example\calculator\logs\server.log -Wait -Tail 20

# 로그 파일 보기
type C:\Users\Dolphinnn\VscodeProjects\mcp_example\calculator\logs\server.log
```

**중요:** Claude Desktop이 서버를 자동으로 시작/종료하므로, 직접 터미널에서 실행한 프로세스와는 별개입니다. Claude Desktop을 재시작하면 새 프로세스가 시작됩니다.

## 사용 예시

Claude Desktop에서 다음과 같이 요청할 수 있습니다:

- "25 곱하기 4는?"
- "섭씨 30도를 화씨로 변환해줘"
- "100의 20%는 얼마야?"
- "5km는 몇 마일이야?"
- "100만원을 연 5% 이율로 10년간 복리로 예치하면 얼마가 되나요?"

## 학습 포인트

이 프로젝트는 MCP의 핵심 개념을 배우기에 적합합니다:

1. **Tools 정의**: 여러 개의 도구를 정의하고 각각의 입력 스키마를 설정
2. **파라미터 검증**: enum, required 필드 등을 통한 입력 검증
3. **에러 처리**: try-catch를 통한 안전한 에러 처리
4. **실용적 기능**: 실제로 유용한 계산 기능 제공

## 확장 아이디어

- 고급 수학 함수 (삼각함수, 로그, 지수 등)
- 날짜/시간 계산
- 통계 계산 (평균, 중앙값, 표준편차)
- 환율 변환 (실시간 API 연동)
- 계산 이력 저장 기능
