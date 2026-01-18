# MCP 강의 예제 프로젝트

Model Context Protocol (MCP)를 학습하기 위한 4가지 예제 프로젝트입니다.

## 프로젝트 구조

```
mcp_example/
├── .venv/                    # Python 가상환경
├── calculator/               # 1. 계산기 서버
├── file-explorer/            # 2. 파일 탐색 서버
├── memo-system/              # 3. 메모 관리 서버
├── rag-system/               # 4. RAG 시스템 서버
└── README.md
```

## 가상환경 설정

### 1. 가상환경 활성화

**Windows (CMD):**
```cmd
.venv\Scripts\activate
```

**Windows (PowerShell):**
```powershell
.venv\Scripts\Activate.ps1
```

**macOS/Linux:**
```bash
source .venv/bin/activate
```

### 2. 각 프로젝트 의존성 설치

```bash
# 계산기
cd calculator
pip install -r requirements.txt

# 파일 탐색기
cd ../file-explorer
pip install -r requirements.txt

# 메모 시스템
cd ../memo-system
pip install -r requirements.txt

# RAG 시스템 (가장 큰 의존성)
cd ../rag-system
pip install -r requirements.txt
```

### 3. 또는 한 번에 모두 설치

```bash
pip install -r calculator/requirements.txt
pip install -r file-explorer/requirements.txt
pip install -r memo-system/requirements.txt
pip install -r rag-system/requirements.txt
```

## 프로젝트별 개요

### 1. Calculator (계산기)
- **학습 내용**: Tools 기본 사용법
- **기능**: 사칙연산, 온도 변환, 단위 변환, 복리 계산
- **의존성**: `mcp` only
- **난이도**: ⭐ 입문

### 2. File Explorer (파일 탐색)
- **학습 내용**: 파일 시스템 작업, 에러 처리
- **기능**: 디렉토리 조회, 파일 읽기/쓰기, 검색
- **의존성**: `mcp` only
- **난이도**: ⭐⭐ 초급

### 3. Memo System (메모 관리)
- **학습 내용**: Resources + Tools 통합
- **기능**: 메모 CRUD, 태그 시스템, 검색
- **의존성**: `mcp` only
- **난이도**: ⭐⭐⭐ 중급

### 4. RAG System (의미 검색)
- **학습 내용**: 벡터 임베딩, FAISS, RAG 패턴
- **기능**: 문서 임베딩, 의미 검색, 컨텍스트 생성
- **의존성**: `mcp`, `faiss-cpu`, `sentence-transformers`, `torch`
- **난이도**: ⭐⭐⭐⭐ 고급

## Claude Desktop 설정

**Windows** (`%APPDATA%\Claude\claude_desktop_config.json`):

```json
{
  "mcpServers": {
    "calculator": {
      "command": "C:\\Users\\Dolphinnn\\VscodeProjects\\mcp_example\\.venv\\Scripts\\python.exe",
      "args": ["C:\\Users\\Dolphinnn\\VscodeProjects\\mcp_example\\calculator\\src\\calculator_server.py"]
    },
    "file-explorer": {
      "command": "C:\\Users\\Dolphinnn\\VscodeProjects\\mcp_example\\.venv\\Scripts\\python.exe",
      "args": ["C:\\Users\\Dolphinnn\\VscodeProjects\\mcp_example\\file-explorer\\src\\file_explorer_server.py"]
    },
    "memo-system": {
      "command": "C:\\Users\\Dolphinnn\\VscodeProjects\\mcp_example\\.venv\\Scripts\\python.exe",
      "args": ["C:\\Users\\Dolphinnn\\VscodeProjects\\mcp_example\\memo-system\\src\\memo_server.py"]
    },
    "rag-system": {
      "command": "C:\\Users\\Dolphinnn\\VscodeProjects\\mcp_example\\.venv\\Scripts\\python.exe",
      "args": ["C:\\Users\\Dolphinnn\\VscodeProjects\\mcp_example\\rag-system\\src\\rag_server.py"]
    }
  }
}
```

**macOS/Linux** (`~/Library/Application Support/Claude/claude_desktop_config.json`):

```json
{
  "mcpServers": {
    "calculator": {
      "command": "/path/to/mcp_example/.venv/bin/python",
      "args": ["/path/to/calculator/src/calculator_server.py"]
    },
    "file-explorer": {
      "command": "/path/to/mcp_example/.venv/bin/python",
      "args": ["/path/to/file-explorer/src/file_explorer_server.py"]
    },
    "memo-system": {
      "command": "/path/to/mcp_example/.venv/bin/python",
      "args": ["/path/to/memo-system/src/memo_server.py"]
    },
    "rag-system": {
      "command": "/path/to/mcp_example/.venv/bin/python",
      "args": ["/path/to/rag-system/src/rag_server.py"]
    }
  }
}
```

## 로그 확인

### 통합 로그 (모든 서버)
모든 MCP 서버의 로그가 하나의 파일에 통합됩니다: `mcp_servers.log`

**PowerShell에서 통합 로그 보기:**
```powershell
# PowerShell 인코딩 설정
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

# 통합 로그 실시간 모니터링
Get-Content C:\Users\Dolphinnn\VscodeProjects\mcp_example\mcp_servers.log -Wait -Tail 20
```

통합 로그 형식:
```
[2026-01-19 02:30:15] [calculator] 🚀 MCP 계산기 서버 시작
[2026-01-19 02:30:16] [file-explorer] 🚀 MCP 파일 탐색 서버 시작
[2026-01-19 02:30:17] [memo-system] 🚀 MCP 메모 시스템 서버 시작
[2026-01-19 02:30:18] [rag-system] 🚀 MCP RAG 시스템 서버 시작
[2026-01-19 02:30:20] [calculator] 🔧 도구 호출: calculate
```

### 개별 로그
각 서버는 자체 `logs/server.log` 파일에도 로그를 저장합니다.

**PowerShell에서 개별 로그 보기:**
```powershell
# 개별 서버 로그 실시간 모니터링
Get-Content C:\Users\Dolphinnn\VscodeProjects\mcp_example\calculator\logs\server.log -Wait -Tail 20
Get-Content C:\Users\Dolphinnn\VscodeProjects\mcp_example\file-explorer\logs\server.log -Wait -Tail 20
Get-Content C:\Users\Dolphinnn\VscodeProjects\mcp_example\memo-system\logs\server.log -Wait -Tail 20
Get-Content C:\Users\Dolphinnn\VscodeProjects\mcp_example\rag-system\logs\server.log -Wait -Tail 20
```

## 시스템 요구사항

### 최소 사양 (Calculator, File Explorer, Memo System)
- Python 3.8+
- RAM: 2GB
- 디스크: 100MB

### 권장 사양 (RAG System 포함)
- Python 3.8+
- RAM: 8GB 이상
- 디스크: 3GB 이상
- CPU: 쿼드코어 이상

## 학습 순서 추천

1. **Calculator** - MCP Tools 기본 개념
2. **File Explorer** - 파일 작업 및 에러 처리
3. **Memo System** - Resources 개념 추가
4. **RAG System** - 실전 응용 (벡터 검색)

## 라이선스

MIT License

## 문의

각 프로젝트 디렉토리의 README.md를 참고하세요.
