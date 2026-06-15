# import os
# from pypdf import PdfReader
# import ollama

# # 셋팅 및 환경 설정
# MODEL_NAME = "gemma4"  # 사용 환경에 맞는 gemma 모델명 지정

# def extract_text_from_pdf(pdf_path: str) -> list[str]:
#     """PDF 파일에서 텍스트를 페이지/문단 단위로 추출하여 적절한 크기로 분할합니다."""
#     if not os.path.exists(pdf_path):
#         raise FileNotFoundError(f"파일을 찾을 수 없습니다: {pdf_path}")
        
#     reader = PdfReader(pdf_path)
#     pages_text = []
    
#     for page in reader.pages:
#         text = page.extract_text()
#         if text and text.strip():
#             pages_text.append(text.strip())
            
#     # 너무 길 경우 컨텍스트 관리를 위해 일정 페이지 단락씩 묶어서 전달 가능
#     return pages_text

# def summarize_chunk(text_chunk: str) -> str:
#     """각 텍스트 블록에 대한 중간 요약을 수행합니다 (Map 단계)."""
#     prompt = f"""
#     아래 제공된 문서 내용을 왜곡 없이 핵심 정보 위주로 한 문단으로 요약해 주세요.
#     원문의 고유 명사나 중요한 수치 데이터는 누락하지 마세요.

#     [문서 내용]
#     {text_chunk}
#     """
    
#     response = ollama.generate(
#         model=MODEL_NAME,
#         prompt=prompt,
#         options={"temperature": 0.2} # 일관성 있는 사실 요약을 위해 낮은 온도로 설정
#     )
#     return response['response'].strip()

# def generate_final_report(summaries: list[str]) -> str:
#     """중간 요약본들을 종합하여 에이전트 지침에 맞춘 최종 분석 보고서를 생성합니다 (Reduce 단계)."""
#     combined_summary = "\n\n".join([f"-[요약 부분]: {s}" for s in summaries])
    
#     system_instruction = """
#     당신은 전문 문서 분석 에이전트입니다. 제공된 요약 조각들을 바탕으로 전체 종합 보고서를 작성하세요.
#     반드시 아래 형식을 지켜서 한국어로 작성해야 합니다:

#     ## 1. 개요 (Overview)
#     - 문서의 핵심 주제 및 목적 기술

#     ## 2. 주요 내용 (Key Findings)
#     - 핵심 발견이나 데이터 포인트들을 대시(-) 기호를 사용하여 깔끔하게 정리

#     ## 3. 종합 분석 및 인사이트 (Insights)
#     - 전체 맥락이 시사하는 기술적/비즈니스적 의미 분석
#     """

#     prompt = f"""
#     다음은 긴 문서에서 추출된 부분별 요약 정보입니다. 이를 종합하여 지침에 맞는 분석 보고서를 완성해 주세요.

#     [요약 정보 집합]
#     {combined_summary}
#     """
    
#     response = ollama.chat(
#         model=MODEL_NAME,
#         messages=[
#             {"role": "system", "content": system_instruction},
#             {"role": "user", "content": prompt}
#         ],
#         options={"temperature": 0.4}
#     )
#     return response['message']['content']

# def main(pdf_file_path: str):
#     print(f"1. [{pdf_file_path}]에서 텍스트 추출 중...")
#     chunks = extract_text_from_pdf(pdf_file_path)
#     print(f"   - 총 {len(chunks)}개의 페이지/섹션이 감지되었습니다.")
    
#     print("\n2. 부분 요약 진행 중 (Map 단계)...")
#     partial_summaries = []
#     for i, chunk in enumerate(chunks, 1):
#         print(f"   - [{i}/{len(chunks)}] 구역 요약 중...")
#         summary = summarize_chunk(chunk)
#         partial_summaries.append(summary)
        
#     print("\n3. 종합 보고서 추출 및 최종 분석 중 (Reduce 단계)...")
#     final_report = generate_final_report(partial_summaries)
    
#     print("\n================ [최종 분석 보고서] ================\n")
#     print(final_report)
#     print("\n====================================================")
    
#     # 결과를 파일로도 자동 저장
#     output_path = pdf_file_path.replace(".pdf", "_analysis_report.md")
#     with open(output_path, "w", encoding="utf-8") as f:
#         f.write(final_report)
#     print(f"\n분석 보고서가 [{output_path}]에 저장되었습니다.")

# if __name__ == "__main__":
#     # 분석하고자 하는 PDF 파일 경로 입력
    
#     target_pdf = input("pdf 파일명을 입력해주세요")
#     # target_pdf = "sample.pdf" 
#     # target_pdf = "sample.pdf" 
    
#     # 테스트용 파일이 없을 경우 예외 처리
#     if not os.path.exists(target_pdf):
#         print(f"[{target_pdf}] 파일이 경로에 없습니다. 실제 사용할 PDF 파일명으로 변경하여 실행해 주세요.")
#     else:
#         main(target_pdf)

import os
from pypdf import PdfReader
import ollama
import time

# 1. 내 로컬 사양에 맞는 Gemma 4 모델 지정 (가볍고 빠른 E4B 혹은 고성능 26b/31b)
MODEL_NAME = "gemma4:e4b"  # VRAM이 작다면 e4b, 여유가 있다면 26b 추천

def extract_full_text_from_pdf(pdf_path: str) -> str:
    """PDF 전체 페이지의 텍스트를 하나로 결합합니다."""
    if not os.path.exists(pdf_path):
        raise FileNotFoundError(f"파일을 찾을 수 없습니다: {pdf_path}")
        
    reader = PdfReader(pdf_path)
    full_text_list = []
    
    for i, page in enumerate(reader.pages, 1):
        text = page.extract_text()
        if text and text.strip():
            # Gemma 4가 문맥을 파악하기 쉽도록 페이지 구분을 명시해 줍니다.
            full_text_list.append(f"[Page {i}]\n{text.strip()}")
            
    return "\n\n".join(full_text_list)

def analyze_document_at_once(full_text: str) -> str:
    """Gemma 4의 대용량 컨텍스트를 활용하여 전체 문서를 한 번에 분석합니다."""
    
    system_instruction = """
    당신은 대용량 전문 문서를 정밀하게 분석하는 AI 에이전트입니다.
    제공된 문서 전체 내용을 완벽히 이해하고, 누락이나 왜곡 없이 구조화된 보고서를 작성해 주세요.
    반드시 아래 형식을 지켜서 한국어로 작성해야 합니다:

    ## 1. 개요 (Overview)
    - 문서의 핵심 주제 및 목적 기술

    ## 2. 주요 내용 (Key Findings)
    - 문서 전반에서 발견된 핵심 발견이나 데이터 포인트들을 대시(-) 기호를 사용하여 깔끔하게 정리

    ## 3. 종합 분석 및 인사이트 (Insights)
    - 전체 맥락이 시사하는 기술적/비즈니스적 의미 분석
    """

    prompt = f"""
    아래는 분석할 PDF 문서의 전체 텍스트입니다. 지침서에 맞추어 종합 분석 보고서를 작성해 주세요.

    [문서 전체 텍스트]
    {full_text}
    """
    
    # Gemma 4의 Long Context를 온전히 활용하기 위해 num_ctx 옵션을 넉넉히 설정 (예: 32k 또는 64k)
    response = ollama.chat(
        model=MODEL_NAME,
        messages=[
            {"role": "system", "content": system_instruction},
            {"role": "user", "content": prompt}
        ],
        options={
            "temperature": 0.3,
            "num_ctx": 32768  # 28페이지 분량을 넉넉히 담을 수 있도록 컨텍스트 크기 지정
        }
    )
    print(response['message']['content'])
    return response['message']['content']

def main(pdf_file_path: str):
    start_time = time.time()
    
    print(f"1. [{pdf_file_path}]에서 전체 텍스트 추출 중...")
    full_text = extract_full_text_from_pdf(pdf_file_path)
    print(full_text)
    print(f"   - 추출 완료 (총 글자 수: {len(full_text)} 자)")
    
    print(f"\n2. Gemma 4 ({MODEL_NAME}) 활용 전체 문서 One-Shot 분석 시작...")
    print("   - 대용량 문맥을 한 번에 처리 중이므로 잠시만 기다려주세요...")
    
    final_report = analyze_document_at_once(full_text)
    
    print("\n================ [최종 분석 보고서] ================\n")
    print(final_report)
    print("\n====================================================")
    
    # 결과 저장
    output_path = pdf_file_path.replace(".pdf", "_gemma4_report.md")
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(final_report)
        
    end_time = time.time()
    print(f"\n분석 완료! 소요 시간: {end_time - start_time:.2f}초")
    print(f"보고서가 [{output_path}]에 저장되었습니다.")

if __name__ == "__main__":
    target_pdf = input("pdf 파일을 입력해주세요") 
    # target_pdf = "sample.pdf" 
    if not os.path.exists(target_pdf):
        print(f"[{target_pdf}] 파일이 없습니다.")
    else:
        main(target_pdf)