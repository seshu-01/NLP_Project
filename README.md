# Task Intelligence: NLP Meeting Assistant

## 1. Project Overview
This project implements a privacy-focused, hybrid NLP system for extracting and managing tasks from meeting conversations. It moves away from cloud-based LLMs by utilizing a lightweight, fine-tuned transformer model combined with a symbolic rule engine for high-precision entity extraction.

## 2. Technical Architecture
The system follows a three-stage pipeline:

1.  **Classification (DistilBERT)**: A fine-tuned `distilbert-base-uncased` model classifies sentences into four dialogue acts: `TASK`, `DELAY`, `APPROVAL`, and `OTHER`.
2.  **Extraction (Rule Engine)**: A regex-based engine extracts specific entities from the classified utterances:
    *   **Owner**: Identifies the responsible person using name-entity mapping.
    *   **Deadline**: Identifies the target weekday.
    *   **Delay**: Quantifies requested extensions (e.g., "2 more days").
3.  **Reasoning (State Machine & Temporal Resolver)**: A state-managed logic layer tracks the "current task" and "pending delay". It resolves temporal expressions (e.g., resolving "Friday + 2 days" to "Sunday") using modulo arithmetic.

## 3. Dataset
The model was trained on a custom dataset of **550+ samples**:
*   **Synthetic Core**: High-variety templates for task assignments and delays.
*   **Real-world Dialogue**: Mapped samples from the **Switchboard Dialog Act Corpus (SwDA)** and **MultiWOZ** for increased linguistic realism.

## 4. How to Run
1.  **Dataset Generation**: `python generate_dataset.py`
2.  **Training**: `python train.py` (saves to `./results/final_model`)
3.  **Inference & Demo**: `python main.py`

## 5. Submission Narrative
> "Fine-tuned DistilBERT for dialogue act classification, combined with rule-based entity extraction and temporal reasoning for task generation."

---
**Course Project: Mohit Chowdhary (NLP Research)**
