"""Record completed reasoning and transformer artifacts without upstream coupling."""
from sovereign_stirpes import StirpesRecorder, reasoning_result_fingerprint, transformer_output_fingerprint

def main(reasoning_result, meta_assessment, transformer_output, token_ids=()):
    recorder = StirpesRecorder()
    reasoning_record = recorder.record(
        reasoning_result_fingerprint(reasoning_result, meta_assessment),
        session_id="example-session",
    )
    transformer_record = recorder.record(
        transformer_output_fingerprint(transformer_output, token_ids=token_ids),
        session_id="example-session",
    )
    return reasoning_record, transformer_record

if __name__ == "__main__":
    print("Pass completed ReasoningResult, MetaAssessment, and transformer output objects to main().")
