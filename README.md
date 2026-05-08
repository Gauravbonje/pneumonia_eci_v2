Pneumonia Detection with Explanation Consensus Index (ECI v2)

Project Overview

This research project implements a robust Pneumonia Detection framework using the EfficientNet-B4 architecture. The core contribution is the ECI v2 (Explanation Consensus Index) framework, which quantifies the reliability of Explainable AI (XAI) outputs. By integrating four distinct attribution methods—Grad-CAM, Integrated Gradients, SHAP, and LIME—this system detects when a model makes a correct prediction based on medically irrelevant features (spurious correlations), such as radiographic markers or image corners.

Research Team (Bennett University, Batch 2023-2027)

Gaurav Yadav: Lead Researcher and AI Architecture

Chinmay Chakraborty: Data Pipeline and XAI Integration

Ritik Raj: Evaluation Metrics and Visualization

Key Features

EfficientNet-B4 Backbone: Utilizes compound scaling for high-resolution feature extraction from Chest X-rays.

2-Phase Training: Implements a frozen backbone training phase followed by a deep fine-tuning phase for optimal weight convergence.

ECI v2 Framework: A novel consensus metric incorporating Lung-Mask Gating (LMG) and Corner Penalty (CP) to audit model reasoning.

Multi-Method XAI: Combines gradient-based, axiomatic, and perturbation-based explanations for a comprehensive audit trail.

M2 Silicon Optimization: Fully compatible with Apple Silicon GPU acceleration via the PyTorch MPS backend.

Technical Methodology

1. Preprocessing Pipeline

CLAHE (Contrast Limited Adaptive Histogram Equalization) is applied to enhance pulmonary textures.

Automated lung segmentation masks are generated using the R231 model to provide anatomical constraints for XAI evaluations.

2. Model Architecture

Backbone: EfficientNet-B4 (pretrained on ImageNet).

Modified Head: Dropout (0.4) followed by a single-unit Linear layer for binary classification.

Optimizer: AdamW with Cosine Annealing learning rate scheduling.

3. The XAI Audit Logic (10-Sample Limitation)

A critical component of this project is the XAI reliability audit. Explainable AI methods like SHAP and LIME are computationally intensive. LIME, in particular, requires fitting multiple local linear models per image, which significantly increases processing time.

Implementation: In the configuration file (config.py), XAI_EVAL_LIMIT is set to 10.

Purpose: The full suite of XAI methods (Grad-CAM + IG + SHAP + LIME) is executed on the first 10 random samples of the test set. This provides a representative "Audit" of the model's logic.

Scalability: The remaining 800+ test images undergo fast inference to compute standard classification metrics (Accuracy, AUROC), ensuring the evaluation is efficient while still providing deep-dive visual evidence for the research paper.

Installation and Setup

Prerequisites

Python 3.10

Conda environment

Apple M2 Silicon (Recommended for MPS acceleration)

Environment Configuration

conda create -n eci_v2 python=3.10
conda activate eci_v2
pip install -r requirements.txt


Running the Pipeline

To run the full evaluation and generate all publication-ready figures using the pretrained weights:

python run_pipeline.py --eval-only


Experimental Results

Classification Performance

AUROC: 0.9891

Accuracy: 94.77%

Recall: 95.01%

F1-Score: 0.9636

ECI v2 Reliability Findings

Despite the high AUROC, the ECI v2 framework revealed significant model bias:

Mean Corner Penalty: 0.3968

Analysis: This indicates that approximately 39.6% of the model's predictive energy was focused on image borders and radiographic markers rather than pulmonary pathology.

Flagged Rate: 100% of analyzed samples were flagged for radiologist review, demonstrating that high confidence (0.99) does not always correlate with trustworthy clinical reasoning.

Directory Structure

src/config.py: Central hyperparameters and paths.

src/eci_v2.py: Mathematical implementation of the consensus framework.

src/xai_engine.py: Integrated Grad-CAM, IG, SHAP, and LIME logic.

src/train.py: 2-phase training engine.

outputs/figures/: Generated ROC curves, ECI scatter plots, and XAI panels.

Acknowledgements

This research was conducted at the Department of Computer Science Engineering, Bennett University (2026). We acknowledge the use of the Kaggle Chest X-ray (Pneumonia) dataset and the lungmask library for anatomical segmentation.
