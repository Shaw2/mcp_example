#!/usr/bin/env python3
"""
MCP 계산기 서버
기본 계산 및 유틸리티 기능을 제공하는 MCP 서버입니다.
"""

import asyncio
import math
import sys
from datetime import datetime
from pathlib import Path
from mcp.server import Server
from mcp.types import Tool, TextContent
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
    global_log_message = f"[{timestamp}] [calculator] {message}"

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
app = Server("mcp-calculator")


# 단위 변환 함수
def convert_units(value: float, from_unit: str, to_unit: str) -> float:
    """단위 변환 함수"""
    # 길이 변환 (미터 기준)
    length_units = {
        "km": 1000,
        "m": 1,
        "cm": 0.01,
        "mile": 1609.344,
        "yard": 0.9144,
        "foot": 0.3048,
        "inch": 0.0254,
    }

    # 무게 변환 (그램 기준)
    weight_units = {
        "kg": 1000,
        "g": 1,
        "lb": 453.592,
        "oz": 28.3495,
    }

    # 부피 변환 (리터 기준)
    volume_units = {
        "l": 1,
        "ml": 0.001,
        "gal": 3.78541,
    }

    # 단위 타입 결정
    units = None
    if from_unit in length_units and to_unit in length_units:
        units = length_units
    elif from_unit in weight_units and to_unit in weight_units:
        units = weight_units
    elif from_unit in volume_units and to_unit in volume_units:
        units = volume_units
    else:
        raise ValueError("호환되지 않는 단위입니다")

    # 기준 단위로 변환 후 목표 단위로 변환
    base_value = value * units[from_unit]
    return base_value / units[to_unit]


@app.list_tools()
async def list_tools() -> list[Tool]:
    """사용 가능한 도구 목록 반환"""
    log("📋 도구 목록 요청됨")
    return [
        Tool(
            name="calculate",
            description="기본 수학 연산을 수행합니다 (더하기, 빼기, 곱하기, 나누기)",
            inputSchema={
                "type": "object",
                "properties": {
                    "operation": {
                        "type": "string",
                        "enum": ["add", "subtract", "multiply", "divide"],
                        "description": "수행할 연산 종류",
                    },
                    "a": {
                        "type": "number",
                        "description": "첫 번째 숫자",
                    },
                    "b": {
                        "type": "number",
                        "description": "두 번째 숫자",
                    },
                },
                "required": ["operation", "a", "b"],
            },
        ),
        Tool(
            name="convert_temperature",
            description="섭씨와 화씨 온도를 변환합니다",
            inputSchema={
                "type": "object",
                "properties": {
                    "value": {
                        "type": "number",
                        "description": "변환할 온도 값",
                    },
                    "from": {
                        "type": "string",
                        "enum": ["celsius", "fahrenheit"],
                        "description": "현재 온도 단위",
                    },
                    "to": {
                        "type": "string",
                        "enum": ["celsius", "fahrenheit"],
                        "description": "변환할 온도 단위",
                    },
                },
                "required": ["value", "from", "to"],
            },
        ),
        Tool(
            name="calculate_percentage",
            description="퍼센트 계산을 수행합니다",
            inputSchema={
                "type": "object",
                "properties": {
                    "value": {
                        "type": "number",
                        "description": "기준 값",
                    },
                    "percentage": {
                        "type": "number",
                        "description": "퍼센트 (예: 20은 20%)",
                    },
                    "operation": {
                        "type": "string",
                        "enum": ["of", "increase", "decrease"],
                        "description": "연산 종류: of(~의 X%), increase(X% 증가), decrease(X% 감소)",
                    },
                },
                "required": ["value", "percentage", "operation"],
            },
        ),
        Tool(
            name="convert_units",
            description="길이, 무게, 부피 단위를 변환합니다",
            inputSchema={
                "type": "object",
                "properties": {
                    "value": {
                        "type": "number",
                        "description": "변환할 값",
                    },
                    "from": {
                        "type": "string",
                        "enum": [
                            "km", "m", "cm", "mile", "yard", "foot", "inch",
                            "kg", "g", "lb", "oz",
                            "l", "ml", "gal"
                        ],
                        "description": "현재 단위",
                    },
                    "to": {
                        "type": "string",
                        "enum": [
                            "km", "m", "cm", "mile", "yard", "foot", "inch",
                            "kg", "g", "lb", "oz",
                            "l", "ml", "gal"
                        ],
                        "description": "변환할 단위",
                    },
                },
                "required": ["value", "from", "to"],
            },
        ),
        Tool(
            name="calculate_compound_interest",
            description="복리 이자를 계산합니다",
            inputSchema={
                "type": "object",
                "properties": {
                    "principal": {
                        "type": "number",
                        "description": "원금",
                    },
                    "rate": {
                        "type": "number",
                        "description": "연이율 (예: 5는 5%)",
                    },
                    "time": {
                        "type": "number",
                        "description": "기간 (년)",
                    },
                    "frequency": {
                        "type": "number",
                        "description": "연간 복리 횟수 (1=연복리, 12=월복리)",
                        "default": 1,
                    },
                },
                "required": ["principal", "rate", "time"],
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

        if name == "calculate":
            operation = arguments["operation"]
            a = arguments["a"]
            b = arguments["b"]

            if operation == "add":
                result = a + b
            elif operation == "subtract":
                result = a - b
            elif operation == "multiply":
                result = a * b
            elif operation == "divide":
                if b == 0:
                    raise ValueError("0으로 나눌 수 없습니다")
                result = a / b

        elif name == "convert_temperature":
            value = arguments["value"]
            from_unit = arguments["from"]
            to_unit = arguments["to"]

            if from_unit == to_unit:
                result = value
            elif from_unit == "celsius" and to_unit == "fahrenheit":
                result = (value * 9 / 5) + 32
            elif from_unit == "fahrenheit" and to_unit == "celsius":
                result = (value - 32) * 5 / 9

        elif name == "calculate_percentage":
            value = arguments["value"]
            percentage = arguments["percentage"]
            operation = arguments["operation"]

            if operation == "of":
                result = (value * percentage) / 100
            elif operation == "increase":
                result = value * (1 + percentage / 100)
            elif operation == "decrease":
                result = value * (1 - percentage / 100)

        elif name == "convert_units":
            value = arguments["value"]
            from_unit = arguments["from"]
            to_unit = arguments["to"]
            result = convert_units(value, from_unit, to_unit)

        elif name == "calculate_compound_interest":
            principal = arguments["principal"]
            rate = arguments["rate"]
            time = arguments["time"]
            frequency = arguments.get("frequency", 1)

            r = rate / 100
            result = principal * math.pow(1 + r / frequency, frequency * time)

        else:
            raise ValueError(f"알 수 없는 도구: {name}")

        log(f"✅ 결과: {result}")
        return [TextContent(type="text", text=f"결과: {result}")]

    except Exception as e:
        log(f"❌ 오류 발생: {str(e)}")
        return [TextContent(type="text", text=f"오류: {str(e)}")]


async def main():
    """서버 실행"""
    log("🚀 MCP 계산기 서버 시작")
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
