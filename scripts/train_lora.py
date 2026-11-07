"""
GemmaDev-Sentinel QLoRA Trainer.
Fine-tunes Gemma 4 on SWE-bench trajectories using Hugging Face PEFT and TRL.
Exports adapter weights to adapters/main_lora/ ready for the competition harness.
"""

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Competition Model Identifier
MODEL_ID = "google/gemma-4-31b-it"  # or "google/gemma-4-12b-it"
DATASET_PATH = ROOT / "data" / "sft_dataset.jsonl"
if not DATASET_PATH.exists():
    DATASET_PATH = ROOT / "sft_dataset.jsonl"

OUTPUT_DIR = ROOT / "adapters" / "main_lora"


def train():
    print("=" * 70)
    print("GemmaDev-Sentinel LoRA Training Pipeline")
    print(f"Target Model: {MODEL_ID}")
    print(f"Output Path:  {OUTPUT_DIR}")
    print("=" * 70)

    try:
        import torch
        from datasets import load_dataset
        from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
        from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig, TrainingArguments
        from trl import SFTTrainer
    except ImportError:
        print("\n[INFO] Missing training dependencies.")
        print("To run LoRA training on GPU, install:")
        print("  pip install torch transformers peft trl datasets bitsandbytes accelerate")
        return

    if not DATASET_PATH.exists():
        print(f"\n[ERROR] Dataset not found! Run 'python sentinel_cli.py sft' first.")
        return

    # 1. 4-bit Quantization Configuration (fits single GPU)
    bnb_config = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_compute_dtype=torch.bfloat16,
        bnb_4bit_use_double_quant=True,
    )

    print("\n[1/4] Loading tokenizer and quantized base model...")
    tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)
    tokenizer.pad_token = tokenizer.eos_token

    model = AutoModelForCausalLM.from_pretrained(
        MODEL_ID,
        quantization_config=bnb_config,
        device_map="auto",
        torch_dtype=torch.bfloat16,
    )
    model = prepare_model_for_kbit_training(model)

    # 2. LoRA Configuration (Targets all linear attention & MLP layers)
    lora_config = LoraConfig(
        r=16,
        lora_alpha=32,
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
        lora_dropout=0.05,
        bias="none",
        task_type="CAUSAL_LM",
    )

    model = get_peft_model(model, lora_config)
    model.print_trainable_parameters()

    # 3. Load SFT Dataset
    print("\n[2/4] Loading formatted trajectories...")
    dataset = load_dataset("json", data_files=str(DATASET_PATH))["train"]

    # 4. Training Arguments
    training_args = TrainingArguments(
        output_dir=str(OUTPUT_DIR),
        per_device_train_batch_size=1,
        gradient_accumulation_steps=8,
        warmup_steps=10,
        max_steps=100,
        learning_rate=2e-4,
        fp16=False,
        bf16=True,
        logging_steps=10,
        save_strategy="no",
        report_to="none",
    )

    # 5. Trainer
    trainer = SFTTrainer(
        model=model,
        train_dataset=dataset,
        peft_config=lora_config,
        args=training_args,
    )

    print("\n[3/4] Starting training loop...")
    trainer.train()

    # 6. Save Adapter Weights for Kaggle Submission
    print(f"\n[4/4] Saving LoRA adapter to {OUTPUT_DIR}...")
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    model.save_pretrained(str(OUTPUT_DIR))
    tokenizer.save_pretrained(str(OUTPUT_DIR))
    print("\n[SUCCESS] Adapter saved! It contains adapter_config.json and adapter_model.safetensors.")


if __name__ == "__main__":
    train()
