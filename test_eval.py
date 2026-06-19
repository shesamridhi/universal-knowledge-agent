
import os
from datasets import Dataset
from ragas import evaluate
from ragas.metrics import faithfulness, answer_relevancy, context_recall
import json
from typing import Any, List, Optional

from langchain_core.language_models.llms import BaseLLM
from langchain_core.embeddings import Embeddings
from langchain_core.outputs import LLMResult

class DummyLLM(BaseLLM):
    def _generate(self, prompts: List[str], stop: Optional[List[str]] = None, run_manager: Any = None, **kwargs: Any) -> LLMResult:
        generations = []
        for prompt in prompts:
            # RAGAS expects JSON output from the LLM for evaluation metrics
            # We'll provide a dummy JSON structure
            dummy_json_output = json.dumps({"answer": "This is a dummy generated answer for: " + prompt, "statements": ["Dummy statement 1", "Dummy statement 2"], "score": 0.5, "reasoning": "Dummy reasoning"})
            generations.append([{"text": dummy_json_output}])
        return LLMResult(generations=generations)

    @property
    def _llm_type(self) -> str:
        return "dummy-llm"

class DummyEmbeddings(Embeddings):
    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [[0.1] * 768 for _ in texts]

    def embed_query(self, text: str) -> list[float]:
        return [0.1] * 768


# Dummy data for evaluation
data = {
    "question": [
        "What is the capital of France?",
        "Who developed the theory of relativity?",
        "What is the main function of the heart?"
    ],
    "answer": [
        "Paris is the capital of France.",
        "Albert Einstein developed the theory of relativity.",
        "The heart pumps blood throughout the body."
    ],
    "contexts": [
        ["Paris is the capital and most populous city of France."],
        ["Albert Einstein was a German-born theoretical physicist who developed the theory of relativity."],
        ["The heart is a muscular organ that pumps blood through the circulatory system."]
    ],
    "ground_truths": [
        ["Paris is the capital of France."],
        ["Albert Einstein."],
        ["To pump blood."]
    ],
    "reference": [
        "Paris is the capital of France.",
        "Albert Einstein developed the theory of relativity.",
        "The heart is a muscular organ that pumps blood throughout the body."
    ]
}

dataset = Dataset.from_dict(data)

# Initialize RAGAS metrics with dummy implementations directly
faithfulness.llm = DummyLLM()
answer_relevancy.llm = DummyLLM()
context_recall.llm = DummyLLM()
context_recall.embeddings = DummyEmbeddings()

def run_evaluation():
    print("Running RAGAS evaluation...")
    result = evaluate(
        dataset,
        metrics=[faithfulness, answer_relevancy, context_recall]
    )
    print("RAGAS Evaluation Results:")
    print(result)
    return result

if __name__ == "__main__":
    run_evaluation()
