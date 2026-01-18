# MCP 파일 시스템 탐색 서버

MCP(Model Context Protocol)를 사용한 파일 시스템 탐색 및 관리 도구 서버입니다.

## 기능

이 MCP 서버는 다음 7가지 도구를 제공합니다:

### 1. list_directory
디렉토리의 파일과 하위 디렉토리 목록 조회

**파라미터:**
- `path`: 조회할 디렉토리 경로
- `show_hidden`: 숨김 파일 표시 여부 (옵션, 기본값 false)

### 2. read_file
파일 내용 읽기

**파라미터:**
- `path`: 읽을 파일 경로
- `encoding`: 파일 인코딩 (옵션, 기본값 utf-8)

### 3. write_file
파일에 내용 쓰기 (덮어쓰기)

**파라미터:**
- `path`: 쓸 파일 경로
- `content`: 파일에 쓸 내용
- `encoding`: 파일 인코딩 (옵션, 기본값 utf-8)

### 4. create_directory
새 디렉토리 생성

**파라미터:**
- `path`: 생성할 디렉토리 경로
- `parents`: 부모 디렉토리도 함께 생성 (옵션, 기본값 true)

### 5. delete_file
파일 삭제

**파라미터:**
- `path`: 삭제할 파일 경로

### 6. get_file_info
파일 또는 디렉토리 정보 조회

**파라미터:**
- `path`: 조회할 파일/디렉토리 경로

### 7. search_files
패턴으로 파일 검색

**파라미터:**
- `directory`: 검색할 디렉토리 경로
- `pattern`: 검색 패턴 (예: *.txt, test*.py)
- `recursive`: 하위 디렉토리 포함 검색 (옵션, 기본값 true)

## 설치

```bash
cd file-explorer
pip install -r requirements.txt
```

## 실행

```bash
python src/file_explorer_server.py
```

## MCP 클라이언트에서 사용하기

Claude Desktop 설정 파일에 다음을 추가하세요:

**Windows** (`%APPDATA%\Claude\claude_desktop_config.json`):
```json
{
  "mcpServers": {
    "file-explorer": {
      "command": "python",
      "args": ["C:\\Users\\Dolphinnn\\VscodeProjects\\mcp_example\\file-explorer\\src\\file_explorer_server.py"]
    }
  }
}
```

**macOS/Linux** (`~/Library/Application Support/Claude/claude_desktop_config.json`):
```json
{
  "mcpServers": {
    "file-explorer": {
      "command": "python3",
      "args": ["/path/to/file-explorer/src/file_explorer_server.py"]
    }
  }
}
```

## 로그 확인하기

로그 파일은 자동으로 UTF-8 인코딩으로 저장됩니다:

```powershell
# PowerShell에서 실시간 모니터링
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
Get-Content C:\Users\Dolphinnn\VscodeProjects\mcp_example\file-explorer\logs\server.log -Wait -Tail 20
```

또는 VSCode에서 로그 파일을 직접 열어 확인할 수 있습니다.

## 사용 예시

Claude Desktop에서 다음과 같이 요청할 수 있습니다:

- "C:\Users 디렉토리의 파일 목록을 보여줘"
- "C:\test\sample.txt 파일을 읽어줘"
- "C:\workspace\test.py 파일에 'print(\"Hello\")' 내용을 써줘"
- "C:\projects\new_folder 디렉토리를 만들어줘"
- "C:\temp 디렉토리에서 .txt 파일을 모두 찾아줘"
- "C:\data\report.txt 파일의 정보를 알려줘"

## 보안 고려사항

**중요:** 이 서버는 파일 시스템에 대한 전체 접근 권한을 가집니다. 프로덕션 환경에서는 다음을 고려하세요:

- 특정 디렉토리로 접근 제한
- 파일 크기 제한
- 민감한 파일 접근 차단
- 삭제 작업 확인 절차 추가

## 학습 포인트

이 프로젝트는 MCP의 핵심 개념을 배우기에 적합합니다:

1. **Tools 정의**: 파일 시스템 작업을 위한 다양한 도구 정의
2. **에러 처리**: 파일/디렉토리 존재 여부, 권한 등의 예외 처리
3. **경로 처리**: pathlib을 사용한 안전한 경로 처리
4. **실용적 기능**: 실제 파일 시스템 관리에 유용한 기능 제공

## 확장 아이디어

- 파일 복사/이동 기능
- 파일 압축/해제
- 파일 내용 검색 (grep)
- 파일 비교
- 파일 감시 (변경 감지)
- 파일 업로드/다운로드 (HTTP)
