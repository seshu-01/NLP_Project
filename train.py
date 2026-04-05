import torch
from datasets import load_dataset
from transformers import DistilBertTokenizer, DistilBertForSequenceClassification
from transformers import Trainer, TrainingArguments
import os

# 1. Device check
device = "cuda" if torch.cuda.is_available() else "cpu"
print(f"Training on device: {device.upper()}")

# 2. Load CSV
dataset = load_dataset("csv", data_files="dataset.csv")

# 3. Labels mapping
labels = {"TASK": 0, "DELAY": 1, "APPROVAL": 2, "OTHER": 3}   

def encode(example):
    example["label"] = labels[example["label"]]
    return example

dataset = dataset.map(encode)

# 4. Tokenization
tokenizer = DistilBertTokenizer.from_pretrained("distilbert-base-uncased")

def tokenize(example):
    return tokenizer(example["text"], truncation=True, padding="max_length", max_length=128)

dataset = dataset.map(tokenize, batched=True)

# 5. Model setup
model = DistilBertForSequenceClassification.from_pretrained(
    "distilbert-base-uncased",
    num_labels=4
).to(device)

# 6. Training Args
training_args = TrainingArguments(
    output_dir="./results",
    num_train_epochs=3,
    per_device_train_batch_size=16 if device == "cuda" else 8,
    logging_steps=10,
    save_strategy="no",
    fp16=(device == "cuda"), # Use mixed precision on GPU
    learning_rate=3e-5,
    weight_decay=0.01
)

# 7. Trainer
trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=dataset["train"]
)

# 8. Train
print("Starting training...")
trainer.train()

# 9. Save final model
os.makedirs("./results/final_model", exist_ok=True)
model.save_pretrained("./results/final_model")
tokenizer.save_pretrained("./results/final_model")
print(f"Training complete. Model saved to ./results/final_model on {device.upper()}")
