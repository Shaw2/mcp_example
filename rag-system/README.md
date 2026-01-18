# MCP RAG 시스템

MCP(Model Context Protocol)를 사용한 의미 기반 검색 및 RAG(Retrieval-Augmented Generation) 시스템입니다.
FAISS 벡터 데이터베이스와 Sentence Transformers를 활용합니다.

## 기능

### Resources (리소스)
문서를 리소스로 제공하여 Claude가 직접 읽을 수 있습니다.
- 문서 목록 조회 (`rag://document/` URI 스키마)
- 개별 문서 내용 읽기

### Tools (도구)
RAG 시스템을 위한 6가지 도구를 제공합니다:

#### 1. add_document
새 문서를 추가하고 벡터 인덱스에 임베딩

**파라미터:**
- `title`: 문서 제목
- `content`: 문서 내용

**동작:**
- 문서를 메타데이터에 저장
- Sentence Transformers로 임베딩 생성
- FAISS 인덱스에 벡터 추가

#### 2. search
의미 기반 검색으로 유사한 문서 찾기

**파라미터:**
- `query`: 검색 쿼리
- `top_k`: 반환할 문서 개수 (기본값: 3)

**동작:**
- 쿼리를 벡터로 임베딩
- FAISS에서 유사도 검색
- 상위 K개 문서 반환

#### 3. get_context
RAG용 컨텍스트 생성 (검색 + 포맷팅)

**파라미터:**
- `query`: 검색 쿼리
- `top_k`: 사용할 문서 개수 (기본값: 3)

**동작:**
- 의미 검색 수행
- 찾은 문서들을 RAG 형식으로 포맷팅
- Claude에게 전달할 컨텍스트 반환

#### 4. list_documents
모든 문서 목록 조회

#### 5. delete_document
문서 삭제 및 인덱스 재구축

**파라미터:**
- `doc_id`: 문서 ID

#### 6. rebuild_index
FAISS 인덱스를 처음부터 재구축

## 기술 스택

- **임베딩 모델**: `all-MiniLM-L6-v2` (384차원, 경량 모델)
- **벡터 DB**: FAISS IndexFlatL2 (L2 거리 기반 검색)
- **데이터 저장**: JSON (메타데이터), FAISS 인덱스 파일

## 설치

```bash
cd rag-system
pip install -r requirements.txt
```

**첫 실행 시 주의:**
- Sentence Transformers 모델이 자동으로 다운로드됩니다 (~90MB)
- 인터넷 연결이 필요합니다

## 실행

```bash
python src/rag_server.py
```

## MCP 클라이언트에서 사용하기

Claude Desktop 설정 파일에 다음을 추가하세요:

**Windows** (`%APPDATA%\Claude\claude_desktop_config.json`):
```json
{
  "mcpServers": {
    "rag-system": {
      "command": "python",
      "args": ["C:\\Users\\Dolphinnn\\VscodeProjects\\mcp_example\\rag-system\\src\\rag_server.py"]
    }
  }
}
```

**macOS/Linux** (`~/Library/Application Support/Claude/claude_desktop_config.json`):
```json
{
  "mcpServers": {
    "rag-system": {
      "command": "python3",
      "args": ["/path/to/rag-system/src/rag_server.py"]
    }
  }
}
```

## 데이터 저장

- **메타데이터**: `data/metadata.json` (문서 정보)
- **FAISS 인덱스**: `data/faiss_index/index.faiss` (벡터 인덱스)
- **인덱스 매핑**: `data/faiss_index/mapping.json` (인덱스 ↔ 문서 ID)
- **로그**: `logs/server.log`

## 사용 예시

### 1. 문서 추가
```
"Python 프로그래밍 기초"라는 제목으로 다음 내용을 추가해줘:
"Python은 간결하고 읽기 쉬운 문법을 가진 고급 프로그래밍 언어입니다."
```

### 2. 의미 검색
```
"프로그래밍 언어"로 검색해줘
```

### 3. RAG 컨텍스트 생성
```
"Python의 특징"에 대한 컨텍스트를 생성해줘
```

### 4. 실제 RAG 사용 예시
```
사용자: "Python은 어떤 언어인가요?"

1. get_context("Python 언어")로 관련 문서 검색
2. 검색된 문서를 컨텍스트로 Claude에게 제공
3. Claude가 컨텍스트 기반으로 답변 생성
```

## 작동 원리

### 문서 추가 흐름
```
문서 입력
  ↓
Sentence Transformers 임베딩 (384차원 벡터)
  ↓
FAISS 인덱스에 추가
  ↓
메타데이터 JSON 저장
```

### 검색 흐름
```
쿼리 입력
  ↓
쿼리 임베딩 생성
  ↓
FAISS L2 거리 검색
  ↓
상위 K개 유사 문서 반환
```

## 임베딩 모델 정보

**all-MiniLM-L6-v2**
- 차원: 384
- 크기: ~90MB
- 속도: 빠름 (CPU에서도 실시간 처리 가능)
- 용도: 문장 유사도, 의미 검색
- 다국어: 주로 영어, 한국어는 제한적

**한국어 성능 향상:**
- 한국어 특화 모델: `jhgan/ko-sroberta-multitask`
- 다국어 모델: `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`

## 학습 포인트

이 프로젝트는 다음을 배우기에 적합합니다:

1. **벡터 임베딩**: Sentence Transformers 사용
2. **벡터 검색**: FAISS 인덱스 생성 및 검색
3. **RAG 패턴**: 검색 → 컨텍스트 생성 → 답변 생성
4. **MCP Resources**: 문서를 리소스로 제공
5. **Lazy Loading**: 임베딩 모델 지연 로딩

## 제한사항 (간단한 버전)

- 문서 전체를 임베딩 (청킹 없음)
- L2 거리만 사용 (코사인 유사도 미지원)
- 메모리 기반 인덱스 (대용량 부적합)
- 하이브리드 검색 미지원 (벡터 only)

## 확장 아이디어

### 성능 개선
- 문서 청킹 (긴 문서 → 여러 조각)
- FAISS IVF 인덱스 (대용량 처리)
- 코사인 유사도 사용

### 기능 추가
- 하이브리드 검색 (벡터 + 키워드)
- Re-ranking (검색 결과 재정렬)
- 파일 업로드 (PDF, DOCX 등)
- 문서 청킹 전략 선택

### 데이터베이스
- PostgreSQL + pgvector
- Pinecone, Weaviate 등 벡터 DB
- Redis Vector Search

## 프로덕션 고려사항

- 임베딩 캐싱
- 배치 처리 (다량 문서 추가)
- 인덱스 버전 관리
- 메타데이터 풍부화 (날짜, 태그, 작성자 등)
- 검색 품질 측정 (precision, recall)
