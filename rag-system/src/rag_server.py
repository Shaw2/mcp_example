#!/usr/bin/env python3
"""
MCP RAG 시스템 서버
FAISS 벡터 데이터베이스를 사용한 의미 검색 및 RAG 시스템입니다.
"""

import asyncio
import json
import sys
import numpy as np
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

# 데이터 저장 경로
DATA_DIR = Path(__file__).parent.parent / "data"
DOCUMENTS_DIR = DATA_DIR / "documents"
INDEX_DIR = DATA_DIR / "faiss_index"
METADATA_FILE = DATA_DIR / "metadata.json"

# 디렉토리 생성
LOG_DIR.mkdir(exist_ok=True)
DATA_DIR.mkdir(exist_ok=True)
DOCUMENTS_DIR.mkdir(exist_ok=True)
INDEX_DIR.mkdir(exist_ok=True)


def log(message: str):
    """로그를 터미널(stderr)과 파일에 동시 출력"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_message = f"[{timestamp}] {message}"
    global_log_message = f"[{timestamp}] [rag-system] {message}"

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


# 전역 변수 (임베딩 모델과 FAISS 인덱스)
embedding_model = None
faiss_index = None
index_to_id = []  # FAISS 인덱스 위치 -> 문서 ID 매핑


def initialize_model():
    """임베딩 모델 초기화 (lazy loading)"""
    global embedding_model
    if embedding_model is None:
        log("🔄 임베딩 모델 로딩 중...")
        from sentence_transformers import SentenceTransformer
        embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
        log("✅ 임베딩 모델 로드 완료")
    return embedding_model


def load_metadata() -> dict[str, Any]:
    """메타데이터 로드"""
    if METADATA_FILE.exists():
        try:
            return json.loads(METADATA_FILE.read_text(encoding="utf-8"))
        except Exception as e:
            log(f"메타데이터 로드 오류: {e}")
            return {}
    return {}


def save_metadata(metadata: dict[str, Any]):
    """메타데이터 저장"""
    try:
        METADATA_FILE.write_text(
            json.dumps(metadata, ensure_ascii=False, indent=2),
            encoding="utf-8"
        )
    except Exception as e:
        log(f"메타데이터 저장 오류: {e}")
        raise


def load_faiss_index():
    """FAISS 인덱스 로드"""
    global faiss_index, index_to_id

    index_file = INDEX_DIR / "index.faiss"
    mapping_file = INDEX_DIR / "mapping.json"

    if index_file.exists() and mapping_file.exists():
        try:
            import faiss
            faiss_index = faiss.read_index(str(index_file))
            index_to_id = json.loads(mapping_file.read_text(encoding="utf-8"))
            log(f"✅ FAISS 인덱스 로드 완료 ({len(index_to_id)}개 문서)")
        except Exception as e:
            log(f"FAISS 인덱스 로드 오류: {e}")
            faiss_index = None
            index_to_id = []
    else:
        faiss_index = None
        index_to_id = []


def save_faiss_index():
    """FAISS 인덱스 저장"""
    global faiss_index, index_to_id

    if faiss_index is None:
        return

    try:
        import faiss
        index_file = INDEX_DIR / "index.faiss"
        mapping_file = INDEX_DIR / "mapping.json"

        faiss.write_index(faiss_index, str(index_file))
        mapping_file.write_text(
            json.dumps(index_to_id, ensure_ascii=False, indent=2),
            encoding="utf-8"
        )
        log("✅ FAISS 인덱스 저장 완료")
    except Exception as e:
        log(f"FAISS 인덱스 저장 오류: {e}")
        raise


# MCP 서버 인스턴스 생성
app = Server("mcp-rag-system")


@app.list_resources()
async def list_resources() -> list[Resource]:
    """사용 가능한 리소스 목록 반환 (문서 목록)"""
    log("📚 리소스 목록 요청됨")

    metadata = load_metadata()
    resources = []

    for doc_id, doc in metadata.items():
        resources.append(
            Resource(
                uri=f"rag://document/{doc_id}",
                name=doc.get("title", "제목 없음"),
                mimeType="text/plain",
                description=f"추가: {doc.get('created_at', 'Unknown')}"
            )
        )

    log(f"📚 {len(resources)}개의 문서 리소스 반환")
    return resources


@app.read_resource()
async def read_resource(uri: str) -> str:
    """리소스 내용 읽기"""
    log(f"📖 리소스 읽기: {uri}")

    if not uri.startswith("rag://document/"):
        raise ValueError("잘못된 URI 형식입니다")

    doc_id = uri.replace("rag://document/", "")
    metadata = load_metadata()

    if doc_id not in metadata:
        raise ValueError(f"문서를 찾을 수 없습니다: {doc_id}")

    doc = metadata[doc_id]
    return doc.get("content", "")


@app.list_tools()
async def list_tools() -> list[Tool]:
    """사용 가능한 도구 목록 반환"""
    log("📋 도구 목록 요청됨")
    return [
        Tool(
            name="add_document",
            description="새 문서를 추가하고 벡터 인덱스에 임베딩합니다",
            inputSchema={
                "type": "object",
                "properties": {
                    "title": {
                        "type": "string",
                        "description": "문서 제목",
                    },
                    "content": {
                        "type": "string",
                        "description": "문서 내용",
                    },
                },
                "required": ["title", "content"],
            },
        ),
        Tool(
            name="search",
            description="의미 기반 검색으로 유사한 문서를 찾습니다",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "검색 쿼리",
                    },
                    "top_k": {
                        "type": "integer",
                        "description": "반환할 문서 개수 (기본값: 3)",
                        "default": 3,
                    },
                },
                "required": ["query"],
            },
        ),
        Tool(
            name="get_context",
            description="RAG용 컨텍스트를 생성합니다 (검색 + 포맷팅)",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "검색 쿼리",
                    },
                    "top_k": {
                        "type": "integer",
                        "description": "사용할 문서 개수 (기본값: 3)",
                        "default": 3,
                    },
                },
                "required": ["query"],
            },
        ),
        Tool(
            name="list_documents",
            description="모든 문서 목록을 조회합니다",
            inputSchema={
                "type": "object",
                "properties": {},
            },
        ),
        Tool(
            name="delete_document",
            description="문서를 삭제하고 인덱스를 재구축합니다",
            inputSchema={
                "type": "object",
                "properties": {
                    "doc_id": {
                        "type": "string",
                        "description": "문서 ID",
                    },
                },
                "required": ["doc_id"],
            },
        ),
        Tool(
            name="rebuild_index",
            description="FAISS 인덱스를 처음부터 재구축합니다",
            inputSchema={
                "type": "object",
                "properties": {},
            },
        ),
    ]


@app.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    """도구 실행 핸들러"""
    global faiss_index, index_to_id

    log(f"🔧 도구 호출: {name}")
    log(f"   파라미터: {arguments}")

    try:
        result = None
        metadata = load_metadata()

        if name == "add_document":
            title = arguments["title"]
            content = arguments["content"]

            # 문서 ID 생성
            doc_id = datetime.now().strftime("%Y%m%d_%H%M%S")
            counter = 1
            original_id = doc_id
            while doc_id in metadata:
                doc_id = f"{original_id}_{counter}"
                counter += 1

            # 메타데이터 저장
            metadata[doc_id] = {
                "title": title,
                "content": content,
                "created_at": datetime.now().isoformat(),
            }
            save_metadata(metadata)

            # 임베딩 생성 및 FAISS 인덱스에 추가
            model = initialize_model()
            embedding = model.encode([content])[0]

            import faiss

            if faiss_index is None:
                # 첫 문서: 새 인덱스 생성
                dimension = len(embedding)
                faiss_index = faiss.IndexFlatL2(dimension)

            faiss_index.add(np.array([embedding], dtype=np.float32))
            index_to_id.append(doc_id)
            save_faiss_index()

            result = f"✅ 문서 추가 완료\nID: {doc_id}\n제목: {title}\n벡터 차원: {len(embedding)}"

        elif name == "search":
            query = arguments["query"]
            top_k = arguments.get("top_k", 3)

            if faiss_index is None or len(index_to_id) == 0:
                result = "검색할 문서가 없습니다. 먼저 문서를 추가해주세요."
            else:
                # 쿼리 임베딩
                model = initialize_model()
                query_embedding = model.encode([query])[0]

                # FAISS 검색
                k = min(top_k, len(index_to_id))
                distances, indices = faiss_index.search(
                    np.array([query_embedding], dtype=np.float32), k
                )

                # 결과 포맷팅
                results = []
                for i, (dist, idx) in enumerate(zip(distances[0], indices[0])):
                    if idx < len(index_to_id):
                        doc_id = index_to_id[idx]
                        doc = metadata.get(doc_id, {})
                        title = doc.get("title", "제목 없음")
                        similarity = 1 / (1 + dist)  # 거리를 유사도로 변환
                        results.append(
                            f"{i+1}. [{doc_id}] {title}\n   유사도: {similarity:.4f}"
                        )

                result = f"🔍 검색 결과 (상위 {k}개)\n\n" + "\n\n".join(results)

        elif name == "get_context":
            query = arguments["query"]
            top_k = arguments.get("top_k", 3)

            if faiss_index is None or len(index_to_id) == 0:
                result = "컨텍스트를 생성할 문서가 없습니다."
            else:
                # 검색 수행
                model = initialize_model()
                query_embedding = model.encode([query])[0]

                k = min(top_k, len(index_to_id))
                distances, indices = faiss_index.search(
                    np.array([query_embedding], dtype=np.float32), k
                )

                # 컨텍스트 생성
                context_parts = [f"검색 쿼리: {query}\n"]
                context_parts.append("=" * 50)

                for i, (dist, idx) in enumerate(zip(distances[0], indices[0])):
                    if idx < len(index_to_id):
                        doc_id = index_to_id[idx]
                        doc = metadata.get(doc_id, {})
                        title = doc.get("title", "제목 없음")
                        content = doc.get("content", "")

                        context_parts.append(f"\n[문서 {i+1}] {title}")
                        context_parts.append("-" * 50)
                        context_parts.append(content)
                        context_parts.append("")

                result = "\n".join(context_parts)

        elif name == "list_documents":
            if not metadata:
                result = "문서가 없습니다."
            else:
                doc_list = []
                for doc_id, doc in metadata.items():
                    title = doc.get("title", "제목 없음")
                    created = doc.get("created_at", "Unknown")
                    doc_list.append(f"📄 {doc_id}: {title}\n   추가: {created}")

                result = f"총 {len(doc_list)}개의 문서\n\n" + "\n\n".join(doc_list)

        elif name == "delete_document":
            doc_id = arguments["doc_id"]

            if doc_id not in metadata:
                raise ValueError(f"문서를 찾을 수 없습니다: {doc_id}")

            # 메타데이터에서 삭제
            del metadata[doc_id]
            save_metadata(metadata)

            # 인덱스 재구축
            faiss_index = None
            index_to_id = []

            if metadata:
                model = initialize_model()
                import faiss

                # 모든 문서 임베딩
                contents = [doc["content"] for doc in metadata.values()]
                embeddings = model.encode(contents)

                # 새 인덱스 생성
                dimension = len(embeddings[0])
                faiss_index = faiss.IndexFlatL2(dimension)
                faiss_index.add(np.array(embeddings, dtype=np.float32))
                index_to_id = list(metadata.keys())

                save_faiss_index()

            result = f"✅ 문서 삭제 완료: {doc_id}\n인덱스 재구축 완료"

        elif name == "rebuild_index":
            if not metadata:
                result = "재구축할 문서가 없습니다."
            else:
                model = initialize_model()
                import faiss

                # 모든 문서 임베딩
                contents = [doc["content"] for doc in metadata.values()]
                embeddings = model.encode(contents)

                # 새 인덱스 생성
                dimension = len(embeddings[0])
                faiss_index = faiss.IndexFlatL2(dimension)
                faiss_index.add(np.array(embeddings, dtype=np.float32))
                index_to_id = list(metadata.keys())

                save_faiss_index()

                result = f"✅ 인덱스 재구축 완료\n총 {len(index_to_id)}개 문서 인덱싱"

        else:
            raise ValueError(f"알 수 없는 도구: {name}")

        log(f"✅ 실행 완료")
        return [TextContent(type="text", text=result)]

    except Exception as e:
        log(f"❌ 오류 발생: {str(e)}")
        import traceback
        traceback.print_exc()
        return [TextContent(type="text", text=f"오류: {str(e)}")]


async def main():
    """서버 실행"""
    log("🚀 MCP RAG 시스템 서버 시작")

    # FAISS 인덱스 로드
    load_faiss_index()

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
