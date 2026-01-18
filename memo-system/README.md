# MCP 메모 관리 시스템

MCP(Model Context Protocol)를 사용한 메모 생성, 조회, 수정, 삭제 시스템입니다.
**Resources**와 **Tools**를 함께 사용하는 예제입니다.

## 기능

### Resources (리소스)
메모를 리소스로 제공하여 Claude가 직접 읽을 수 있습니다.
- 메모 목록 조회 (`memo://` URI 스키마)
- 개별 메모 내용 읽기

### Tools (도구)
메모 관리를 위한 6가지 도구를 제공합니다:

#### 1. create_memo
새 메모 생성

**파라미터:**
- `title`: 메모 제목
- `content`: 메모 내용
- `tags`: 태그 목록 (옵션)

#### 2. list_memos
모든 메모 목록 조회

**파라미터:**
- `tag`: 특정 태그로 필터링 (옵션)

#### 3. get_memo
특정 메모 상세 조회

**파라미터:**
- `memo_id`: 메모 ID

#### 4. update_memo
메모 수정

**파라미터:**
- `memo_id`: 메모 ID
- `title`: 새 제목 (옵션)
- `content`: 새 내용 (옵션)
- `tags`: 새 태그 목록 (옵션)

#### 5. delete_memo
메모 삭제

**파라미터:**
- `memo_id`: 메모 ID

#### 6. search_memos
키워드로 메모 검색

**파라미터:**
- `keyword`: 검색 키워드

## 설치

```bash
cd memo-system
pip install -r requirements.txt
```

## 실행

```bash
python src/memo_server.py
```

## MCP 클라이언트에서 사용하기

Claude Desktop 설정 파일에 다음을 추가하세요:

**Windows** (`%APPDATA%\Claude\claude_desktop_config.json`):
```json
{
  "mcpServers": {
    "memo-system": {
      "command": "python",
      "args": ["C:\\Users\\Dolphinnn\\VscodeProjects\\mcp_example\\memo-system\\src\\memo_server.py"]
    }
  }
}
```

**macOS/Linux** (`~/Library/Application Support/Claude/claude_desktop_config.json`):
```json
{
  "mcpServers": {
    "memo-system": {
      "command": "python3",
      "args": ["/path/to/memo-system/src/memo_server.py"]
    }
  }
}
```

## 데이터 저장

- 메모 데이터: `data/memos.json` (JSON 형식, UTF-8 인코딩)
- 로그: `logs/server.log` (UTF-8 인코딩)

## 사용 예시

Claude Desktop에서 다음과 같이 요청할 수 있습니다:

**메모 생성:**
- "회의록이라는 제목으로 '오늘 팀 회의에서 논의된 내용' 메모를 만들어줘"
- "Python 학습이라는 메모를 만들고 태그는 programming, study로 해줘"

**메모 조회:**
- "모든 메모 목록을 보여줘"
- "programming 태그가 있는 메모만 보여줘"
- "메모 ID가 20260119_143000인 메모를 자세히 보여줘"

**메모 검색:**
- "회의라는 키워드가 포함된 메모를 찾아줘"
- "Python이 들어간 메모를 검색해줘"

**메모 수정:**
- "메모 20260119_143000의 제목을 '중요한 회의록'으로 바꿔줘"
- "메모 20260119_143000에 important 태그를 추가해줘"

**메모 삭제:**
- "메모 20260119_143000을 삭제해줘"

## Resources vs Tools

이 프로젝트는 MCP의 두 가지 핵심 개념을 보여줍니다:

### Resources
- Claude가 능동적으로 읽을 수 있는 데이터
- URI 스키마를 통해 접근 (`memo://메모ID`)
- 메모 목록을 리소스로 제공하면 Claude가 직접 탐색 가능

### Tools
- Claude가 작업을 수행하기 위해 호출하는 함수
- 메모 생성, 수정, 삭제 등의 작업
- 파라미터를 받아 실행하고 결과 반환

## 학습 포인트

이 프로젝트는 MCP의 핵심 개념을 배우기에 적합합니다:

1. **Resources 구현**: `@app.list_resources()`, `@app.read_resource()`
2. **Tools 구현**: CRUD 작업을 도구로 제공
3. **데이터 영속성**: JSON 파일을 사용한 데이터 저장
4. **URI 스키마**: 커스텀 URI (`memo://`) 사용
5. **태그 시스템**: 메모 분류 및 필터링

## 확장 아이디어

- 메모 카테고리/폴더 기능
- 메모 간 링크 연결
- 마크다운 지원
- 메모 공유 기능
- 첨부 파일 지원
- 메모 버전 관리
- 알림 및 리마인더
- SQLite 데이터베이스 사용
