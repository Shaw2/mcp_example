#!/usr/bin/env python3
"""
MCP 메모 관리 서버
메모 생성, 조회, 수정, 삭제 기능을 제공하는 MCP 서버입니다.
Resources와 Tools를 함께 사용하는 예제입니다.
"""

import asyncio
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Any
from mcp.server import Server
from mcp.types import Tool, TextContent, Resource
import mcp.server.stdio

# 로그 파일 경로 설정
LOG_DIR = Path(__file__).parent.parent / "logs"
LOG_FILE = LOG_DIR / "server.log"
GLOBAL_LOG_FILE = Path(__file__).parent.parent.parent / "mcp_servers.log"

# 메모 저장 경로
DATA_DIR = Path(__file__).parent.parent / "data"
MEMOS_FILE = DATA_DIR / "memos.json"

# 디렉토리 생성
LOG_DIR.mkdir(exist_ok=True)
DATA_DIR.mkdir(exist_ok=True)


def log(message: str):
    """로그를 터미널(stderr)과 파일에 동시 출력"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_message = f"[{timestamp}] {message}"
    global_log_message = f"[{timestamp}] [memo-system] {message}"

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


def load_memos() -> dict[str, Any]:
    """메모 데이터 로드"""
    if MEMOS_FILE.exists():
        try:
            return json.loads(MEMOS_FILE.read_text(encoding="utf-8"))
        except Exception as e:
            log(f"메모 로드 오류: {e}")
            return {}
    return {}


def save_memos(memos: dict[str, Any]):
    """메모 데이터 저장"""
    try:
        MEMOS_FILE.write_text(
            json.dumps(memos, ensure_ascii=False, indent=2),
            encoding="utf-8"
        )
    except Exception as e:
        log(f"메모 저장 오류: {e}")
        raise


# MCP 서버 인스턴스 생성
app = Server("mcp-memo-system")


@app.list_resources()
async def list_resources() -> list[Resource]:
    """사용 가능한 리소스 목록 반환 (메모 목록)"""
    log("📚 리소스 목록 요청됨")

    memos = load_memos()
    resources = []

    for memo_id, memo in memos.items():
        resources.append(
            Resource(
                uri=f"memo://{memo_id}",
                name=memo.get("title", "제목 없음"),
                mimeType="text/plain",
                description=f"작성: {memo.get('created_at', 'Unknown')}"
            )
        )

    log(f"📚 {len(resources)}개의 메모 리소스 반환")
    return resources


@app.read_resource()
async def read_resource(uri: str) -> str:
    """리소스 내용 읽기"""
    log(f"📖 리소스 읽기: {uri}")

    if not uri.startswith("memo://"):
        raise ValueError("잘못된 URI 형식입니다")

    memo_id = uri.replace("memo://", "")
    memos = load_memos()

    if memo_id not in memos:
        raise ValueError(f"메모를 찾을 수 없습니다: {memo_id}")

    memo = memos[memo_id]
    content = f"제목: {memo.get('title', '제목 없음')}\n"
    content += f"작성일: {memo.get('created_at', 'Unknown')}\n"
    content += f"수정일: {memo.get('updated_at', 'Unknown')}\n"
    content += f"태그: {', '.join(memo.get('tags', []))}\n\n"
    content += memo.get('content', '')

    return content


@app.list_tools()
async def list_tools() -> list[Tool]:
    """사용 가능한 도구 목록 반환"""
    log("📋 도구 목록 요청됨")
    return [
        Tool(
            name="create_memo",
            description="새 메모를 생성합니다",
            inputSchema={
                "type": "object",
                "properties": {
                    "title": {
                        "type": "string",
                        "description": "메모 제목",
                    },
                    "content": {
                        "type": "string",
                        "description": "메모 내용",
                    },
                    "tags": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "태그 목록 (옵션)",
                        "default": [],
                    },
                },
                "required": ["title", "content"],
            },
        ),
        Tool(
            name="list_memos",
            description="모든 메모 목록을 조회합니다",
            inputSchema={
                "type": "object",
                "properties": {
                    "tag": {
                        "type": "string",
                        "description": "특정 태그로 필터링 (옵션)",
                    },
                },
            },
        ),
        Tool(
            name="get_memo",
            description="특정 메모를 조회합니다",
            inputSchema={
                "type": "object",
                "properties": {
                    "memo_id": {
                        "type": "string",
                        "description": "메모 ID",
                    },
                },
                "required": ["memo_id"],
            },
        ),
        Tool(
            name="update_memo",
            description="메모를 수정합니다",
            inputSchema={
                "type": "object",
                "properties": {
                    "memo_id": {
                        "type": "string",
                        "description": "메모 ID",
                    },
                    "title": {
                        "type": "string",
                        "description": "새 제목 (옵션)",
                    },
                    "content": {
                        "type": "string",
                        "description": "새 내용 (옵션)",
                    },
                    "tags": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "새 태그 목록 (옵션)",
                    },
                },
                "required": ["memo_id"],
            },
        ),
        Tool(
            name="delete_memo",
            description="메모를 삭제합니다",
            inputSchema={
                "type": "object",
                "properties": {
                    "memo_id": {
                        "type": "string",
                        "description": "메모 ID",
                    },
                },
                "required": ["memo_id"],
            },
        ),
        Tool(
            name="search_memos",
            description="메모 내용에서 키워드를 검색합니다",
            inputSchema={
                "type": "object",
                "properties": {
                    "keyword": {
                        "type": "string",
                        "description": "검색 키워드",
                    },
                },
                "required": ["keyword"],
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
        memos = load_memos()

        if name == "create_memo":
            title = arguments["title"]
            content = arguments["content"]
            tags = arguments.get("tags", [])

            # 새 메모 ID 생성 (타임스탬프 기반)
            memo_id = datetime.now().strftime("%Y%m%d_%H%M%S")

            # 중복 방지
            counter = 1
            original_id = memo_id
            while memo_id in memos:
                memo_id = f"{original_id}_{counter}"
                counter += 1

            memos[memo_id] = {
                "title": title,
                "content": content,
                "tags": tags,
                "created_at": datetime.now().isoformat(),
                "updated_at": datetime.now().isoformat(),
            }

            save_memos(memos)
            result = f"✅ 메모 생성 완료\nID: {memo_id}\n제목: {title}"

        elif name == "list_memos":
            tag_filter = arguments.get("tag")

            if not memos:
                result = "메모가 없습니다."
            else:
                memo_list = []
                for memo_id, memo in memos.items():
                    # 태그 필터링
                    if tag_filter and tag_filter not in memo.get("tags", []):
                        continue

                    tags_str = f"[{', '.join(memo.get('tags', []))}]" if memo.get('tags') else ""
                    memo_list.append(
                        f"📝 {memo_id}: {memo.get('title', '제목 없음')} {tags_str}"
                    )

                if memo_list:
                    result = f"총 {len(memo_list)}개의 메모\n\n" + "\n".join(memo_list)
                else:
                    result = f"태그 '{tag_filter}'에 해당하는 메모가 없습니다."

        elif name == "get_memo":
            memo_id = arguments["memo_id"]

            if memo_id not in memos:
                raise ValueError(f"메모를 찾을 수 없습니다: {memo_id}")

            memo = memos[memo_id]
            tags_str = ", ".join(memo.get("tags", [])) if memo.get("tags") else "없음"

            result = f"📝 메모 ID: {memo_id}\n"
            result += f"제목: {memo.get('title', '제목 없음')}\n"
            result += f"태그: {tags_str}\n"
            result += f"작성일: {memo.get('created_at', 'Unknown')}\n"
            result += f"수정일: {memo.get('updated_at', 'Unknown')}\n\n"
            result += f"내용:\n{memo.get('content', '')}"

        elif name == "update_memo":
            memo_id = arguments["memo_id"]

            if memo_id not in memos:
                raise ValueError(f"메모를 찾을 수 없습니다: {memo_id}")

            memo = memos[memo_id]
            updated = False

            if "title" in arguments:
                memo["title"] = arguments["title"]
                updated = True
            if "content" in arguments:
                memo["content"] = arguments["content"]
                updated = True
            if "tags" in arguments:
                memo["tags"] = arguments["tags"]
                updated = True

            if updated:
                memo["updated_at"] = datetime.now().isoformat()
                save_memos(memos)
                result = f"✅ 메모 수정 완료: {memo_id}"
            else:
                result = "수정할 내용이 없습니다."

        elif name == "delete_memo":
            memo_id = arguments["memo_id"]

            if memo_id not in memos:
                raise ValueError(f"메모를 찾을 수 없습니다: {memo_id}")

            del memos[memo_id]
            save_memos(memos)
            result = f"✅ 메모 삭제 완료: {memo_id}"

        elif name == "search_memos":
            keyword = arguments["keyword"].lower()
            matches = []

            for memo_id, memo in memos.items():
                # 제목 또는 내용에서 검색
                title = memo.get("title", "").lower()
                content = memo.get("content", "").lower()

                if keyword in title or keyword in content:
                    matches.append(
                        f"📝 {memo_id}: {memo.get('title', '제목 없음')}"
                    )

            if matches:
                result = f"검색 결과: {len(matches)}개\n\n" + "\n".join(matches)
            else:
                result = f"'{keyword}'에 대한 검색 결과가 없습니다."

        else:
            raise ValueError(f"알 수 없는 도구: {name}")

        log(f"✅ 실행 완료")
        return [TextContent(type="text", text=result)]

    except Exception as e:
        log(f"❌ 오류 발생: {str(e)}")
        return [TextContent(type="text", text=f"오류: {str(e)}")]


async def main():
    """서버 실행"""
    log("🚀 MCP 메모 시스템 서버 시작")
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
