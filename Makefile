.PHONY: train train-ddp train-ddp-compress train-final train-no-wandb profile benchmark plot test clean help

NPROC ?= 1

help:
	@echo "TrainFlow - Distributed ML Training Orchestrator"
	@echo ""
	@echo "  make train                    Single GPU fault-tolerant training"
	@echo "  make train-ddp                Multi-process DDP with NCCL"
	@echo "  make train-ddp NPROC=2        DDP with 2 GPUs"
	@echo "  make train-ddp-compress       DDP with PowerSGD compression"
	@echo "  make train-final              Full training with W&B monitoring"
	@echo "  make train-no-wandb           Full training without W&B"
	@echo "  make profile                  Profiled training (100 steps)"
	@echo "  make benchmark                Print benchmark results table"
	@echo "  make plot                     Generate benchmark visualization"
	@echo "  make test                     Run fault tolerance test"
	@echo "  make clean                    Remove checkpoints and logs"

train:
	python train.py --config configs/gpt2_wikitext.yaml

train-ddp:
	torchrun --nproc_per_node=$(NPROC) train_ddp.py --config configs/gpt2_wikitext.yaml

train-ddp-compress:
	torchrun --nproc_per_node=$(NPROC) train_ddp.py --config configs/gpt2_wikitext.yaml --compression

train-final:
	python train_final.py --config configs/gpt2_wikitext.yaml

train-no-wandb:
	python train_final.py --config configs/gpt2_wikitext.yaml --no-wandb

profile:
	python train_profiled.py --config configs/gpt2_wikitext.yaml --steps 100

benchmark:
	python benchmarks/summary.py

plot:
	python benchmarks/plot.py

test:
	python tests/test_fault_tolerance.py

clean:
	rm -rf checkpoints/
	rm -rf profiler_logs/
	rm -rf wandb/
	rm -rf logs/
	find . -type d -name "__pycache__" -exec rm -rf {} +