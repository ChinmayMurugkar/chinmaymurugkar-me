"""LoRA fine-tune of a small open model on the prepared tickets (needs a GPU; not run by the tests).

    pip install "trl>=0.20" "peft>=0.15" datasets accelerate      # on the GPU machine
    python lab-15-7-fine-tuning/train.py

Uses an open-weight base such as Qwen/Qwen3-1.7B (check its licence before you ship). Keep the config
and data version with the adapter; every adapter is a candidate until it passes evaluate.py.
"""
import importlib.util
import json
import pathlib
import sys

from datasets import Dataset
from peft import LoraConfig
from trl import SFTConfig, SFTTrainer

LAB = pathlib.Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("prep", LAB / "solution" / "prep.py")
prep = importlib.util.module_from_spec(spec)
sys.modules["prep"] = prep
spec.loader.exec_module(prep)

rows = [json.loads(l) for l in open(LAB / "tickets.jsonl")]
golden = [json.loads(l)["input"] for l in open(LAB.parent / "common" / "golden_triage.jsonl")]
train, dev, dropped = prep.split_and_guard(rows, golden)
print(f"train {len(train)}, dev {len(dev)}, dropped {dropped} (holdout matches or duplicates)")

trainer = SFTTrainer(
    model="Qwen/Qwen3-1.7B",
    train_dataset=Dataset.from_list(prep.build_examples(train)),
    eval_dataset=Dataset.from_list(prep.build_examples(dev)),
    peft_config=LoraConfig(r=16, lora_alpha=32, lora_dropout=0.05, target_modules="all-linear", task_type="CAUSAL_LM"),
    args=SFTConfig(output_dir=str(LAB / "out" / "triage-lora"), num_train_epochs=2, learning_rate=2e-4,
                   per_device_train_batch_size=8, eval_strategy="epoch", logging_steps=10),
)
trainer.train()
trainer.save_model(str(LAB / "out" / "triage-lora"))
