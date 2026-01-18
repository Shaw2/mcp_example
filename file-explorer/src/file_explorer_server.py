#!/usr/bin/env python3
"""
MCP 파일 시스템 탐색 서버
파일 및 디렉토리 탐색, 읽기, 쓰기 기능을 제공하는 MCP 서버입니다.
"""

import asyncio
import os
import sys
from datetime import datetime
from pathlib import Path
from mcp.server import Server
from mcp.types import Tool, TextContent, Resource
import mcp.server.stdio

# 로그 파일 경로 설정
LOG_DIR = Path(__file__).parent.parent / "logs"
LOG_FILE = LOG_DIR / "server.log"
GLOBAL_LOG_FILE = Path(__file__).parent.parent.parent / "mcp_servers.log"

# 로그 디렉토리 생성
LOG_DIR.mkdir(exist_ok=True)


def log(message: str):
    """로그를 터미널(stderr)과 파일에 동시 출력"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_message = f"[{timestamp}] {message}"
    global_log_message = f"[{timestamp}] [file-explorer] {message}"

    # 터미널 출력 (stderr)
    print(log_message, file=sys.stderr, flush=True)

    # 개별 로그 파일 출력 (UTF-8 인코딩)
    try:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(log_message + "\n")
    except Exception as e:
        print(f"로그 파일 쓰기 오류: {e}", file=sys.stderr)

    # 통합 로그 파일 출력 (UTF-8 인코딩)
    try:
        with open(GLOBAL_LOG_FILE, "a", encoding="utf-8") as f:
            f.write(global_log_message + "\n")
    except Exception as e:
        print(f"통합 로그 파일 쓰기 오류: {e}", file=sys.stderr)


# MCP 서버 인스턴스 생성
app = Server("mcp-file-explorer")


@app.list_tools()
async def list_tools() -> list[Tool]:
    """사용 가능한 도구 목록 반환"""
    log("📋 도구 목록 요청됨")
    return [
        Tool(
            name="list_directory",
            description="디렉토리의 파일과 하위 디렉토리 목록을 조회합니다",
            inputSchema={
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "조회할 디렉토리 경로",
                    },
                    "show_hidden": {
                        "type": "boolean",
                        "description": "숨김 파일 표시 여부 (기본값: false)",
                        "default": False,
                    },
                },
                "required": ["path"],
            },
        ),
        Tool(
            name="read_file",
            description="파일의 내용을 읽습니다",
            inputSchema={
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "읽을 파일 경로",
                    },
                    "encoding": {
                        "type": "string",
                        "description": "파일 인코딩 (기본값: utf-8)",
                        "default": "utf-8",
                    },
                },
                "required": ["path"],
            },
        ),
        Tool(
            name="write_file",
            description="파일에 내용을 씁니다 (덮어쓰기)",
            inputSchema={
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "쓸 파일 경로",
                    },
                    "content": {
                        "type": "string",
                        "description": "파일에 쓸 내용",
                    },
                    "encoding": {
                        "type": "string",
                        "description": "파일 인코딩 (기본값: utf-8)",
                        "default": "utf-8",
                    },
                },
                "required": ["path", "content"],
            },
        ),
        Tool(
            name="create_directory",
            description="새 디렉토리를 생성합니다",
            inputSchema={
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "생성할 디렉토리 경로",
                    },
                    "parents": {
                        "type": "boolean",
                        "description": "부모 디렉토리도 함께 생성 (기본값: true)",
                        "default": True,
                    },
                },
                "required": ["path"],
            },
        ),
        Tool(
            name="delete_file",
            description="파일을 삭제합니다",
            inputSchema={
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "삭제할 파일 경로",
                    },
                },
                "required": ["path"],
            },
        ),
        Tool(
            name="get_file_info",
            description="파일 또는 디렉토리의 정보를 조회합니다",
            inputSchema={
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "조회할 파일/디렉토리 경로",
                    },
                },
                "required": ["path"],
            },
        ),
        Tool(
            name="search_files",
            description="특정 패턴과 일치하는 파일을 검색합니다",
            inputSchema={
                "type": "object",
                "properties": {
                    "directory": {
                        "type": "string",
                        "description": "검색할 디렉토리 경로",
                    },
                    "pattern": {
                        "type": "string",
                        "description": "검색 패턴 (예: *.txt, test*.py)",
                    },
                    "recursive": {
                        "type": "boolean",
                        "description": "하위 디렉토리 포함 검색 (기본값: true)",
                        "default": True,
                    },
                },
                "required": ["directory", "pattern"],
            },
        ),
    ]


@app.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    """도구 실행 핸들러"""
    log(f"🔧 도구 호출: {name}")
    log(f"   파라미터: {arguments}")

    try:
        result = None

        if name == "list_directory":
            path = Path(arguments["path"])
            show_hidden = arguments.get("show_hidden", False)

            if not path.exists():
                raise FileNotFoundError(f"디렉토리를 찾을 수 없습니다: {path}")
            if not path.is_dir():
                raise NotADirectoryError(f"디렉토리가 아닙니다: {path}")

            items = []
            for item in sorted(path.iterdir()):
                # 숨김 파일 필터링
                if not show_hidden and item.name.startswith('.'):
                    continue

                item_type = "📁" if item.is_dir() else "📄"
                size = item.stat().st_size if item.is_file() else "-"
                items.append(f"{item_type} {item.name} ({size} bytes)" if isinstance(size, int) else f"{item_type} {item.name}")

            result = f"디렉토리: {path}\n총 {len(items)}개 항목\n\n" + "\n".join(items)

        elif name == "read_file":
            path = Path(arguments["path"])
            encoding = arguments.get("encoding", "utf-8")

            if not path.exists():
                raise FileNotFoundError(f"파일을 찾을 수 없습니다: {path}")
            if not path.is_file():
                raise IsADirectoryError(f"파일이 아닙니다: {path}")

            content = path.read_text(encoding=encoding)
            result = f"파일: {path}\n크기: {len(content)} 문자\n\n{content}"

        elif name == "write_file":
            path = Path(arguments["path"])
            content = arguments["content"]
            encoding = arguments.get("encoding", "utf-8")

            # 부모 디렉토리 생성
            path.parent.mkdir(parents=True, exist_ok=True)

            path.write_text(content, encoding=encoding)
            result = f"파일 저장 완료: {path}\n크기: {len(content)} 문자"

        elif name == "create_directory":
            path = Path(arguments["path"])
            parents = arguments.get("parents", True)

            path.mkdir(parents=parents, exist_ok=True)
            result = f"디렉토리 생성 완료: {path}"

        elif name == "delete_file":
            path = Path(arguments["path"])

            if not path.exists():
                raise FileNotFoundError(f"파일을 찾을 수 없습니다: {path}")
            if path.is_dir():
                raise IsADirectoryError(f"디렉토리는 삭제할 수 없습니다: {path}")

            path.unlink()
            result = f"파일 삭제 완료: {path}"

        elif name == "get_file_info":
            path = Path(arguments["path"])

            if not path.exists():
                raise FileNotFoundError(f"경로를 찾을 수 없습니다: {path}")

            stat = path.stat()
            info = [
                f"경로: {path}",
                f"타입: {'디렉토리' if path.is_dir() else '파일'}",
                f"크기: {stat.st_size} bytes",
                f"생성일: {datetime.fromtimestamp(stat.st_ctime).strftime('%Y-%m-%d %H:%M:%S')}",
                f"수정일: {datetime.fromtimestamp(stat.st_mtime).strftime('%Y-%m-%d %H:%M:%S')}",
            ]
            result = "\n".join(info)

        elif name == "search_files":
            directory = Path(arguments["directory"])
            pattern = arguments["pattern"]
            recursive = arguments.get("recursive", True)

            if not directory.exists():
                raise FileNotFoundError(f"디렉토리를 찾을 수 없습니다: {directory}")

            if recursive:
                matches = list(directory.rglob(pattern))
            else:
                matches = list(directory.glob(pattern))

            if matches:
                files = [f"📄 {match.relative_to(directory)}" for match in matches]
                result = f"검색 결과: {len(matches)}개 파일\n\n" + "\n".join(files)
            else:
                result = "검색 결과가 없습니다."

        else:
            raise ValueError(f"알 수 없는 도구: {name}")

        log(f"✅ 실행 완료")
        return [TextContent(type="text", text=result)]

    except Exception as e:
        log(f"❌ 오류 발생: {str(e)}")
        return [TextContent(type="text", text=f"오류: {str(e)}")]


async def main():
    """서버 실행"""
    log("🚀 MCP 파일 탐색 서버 시작")
    async with mcp.server.stdio.stdio_server() as (read_stream, write_stream):
        log("✅ 서버가 준비되었습니다. Claude Desktop에서 연결을 기다리는 중...")
        await app.run(
            read_stream,
            write_stream,
            app.create_initialization_options()
        )


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        log("⚠️  서버 종료 중...")
    except Exception as e:
        log(f"❌ 서버 오류: {str(e)}")
