# Canonical 200-Point CETRA-AML Build Plan

> This file is the authoritative implementation backlog for the 24-phase Codex program. Do not renumber, rename, delete, merge, or silently reinterpret tasks.

## Foundation and Research Design

1. **Research Scope and Success-Criteria Finalization**
2. **Repository Architecture and Codex Development Standards**
3. **Reproducible Environment, Configuration and CI Setup**
4. **Research-Paper Evidence Matrix and Bibliography Audit**
5. **Experiment Tracking and Artifact Registry**

## Dataset and Graph Pipeline

6. **Unified Dataset Registry and Adapter Interface**
7. **Elliptic Dataset Integration**
8. **Elliptic++ Dataset Integration**
9. **AMLSim Scenario Generation and Integration**
10. **IBM AML Synthetic Dataset Integration**
11. **Elliptic2 Subgraph Dataset Integration**
12. **Ethereum Fraud Dataset Integration**
13. **Additional Dataset Integration: AMLworld, IEEE-CIS, PaySim, YelpChi and Amazon**
14. **Dataset Validation, Schema Checks and Dataset Cards**
15. **Leakage-Safe Random, Temporal and Inductive Split Registry**
16. **Disjoint-Subgraph and Typology-Held-Out Split Creation**
17. **Graph Construction and Structural Feature Engineering**
18. **Temporal Feature and Transaction-Window Engineering**
19. **Laundering Motif and Typology Library Development**

## Detection and Benchmarking

20. **Classical Machine-Learning Baselines**
21. **MLP and Hybrid Feature-Graph Baselines**
22. **GCN Baseline Development**
23. **GraphSAGE Baseline Development**
24. **GAT Baseline Development**
25. **GIN and Skip-GCN Baseline Development**
26. **Temporal GNN and Graph Transformer Development**
27. **Wavelet-Temporal Graph Model Development**
28. **Contrastive Graph Pretraining**
29. **Subgraph Classification Model Development**
30. **Heterogeneous and Multi-Relational GNN Development**
31. **Camouflage-Robust Graph Learning**
32. **Dual Node-Risk and Subgraph-Risk Prediction**
33. **Laundering-Typology Prediction Head**

## Class Imbalance and Data Scarcity

34. **Class Weighting and Cost-Sensitive Learning**
35. **Focal-Loss Experiments**
36. **SMOTE and SMOTE-Tomek Baselines**
37. **Graph Tran-SMOTE Integration**
38. **Graph Augmentation and Edge-Drop Experiments**
39. **LLM-Guided Illicit Subgraph Synthesis**
40. **Synthetic-Graph Realism and Contamination Validation**
41. **Label-Scarcity Experiments**
42. **Unified Imbalance-Handling Benchmark**

## Explainable Graph Intelligence

43. **GNNExplainer Integration**
44. **PGExplainer Integration**
45. **GraphLIME Integration**
46. **SHAP and TreeSHAP Baselines**
47. **Attention-Based Explanation Baseline**
48. **Node-Level Explanation Generation**
49. **Edge-Level Explanation Generation**
50. **Feature-Level Explanation Generation**
51. **Subgraph-Level Explanation Generation**
52. **Jointly Learned Explanatory Graph Mask**
53. **Laundering-Motif Alignment for Explanations**
54. **Explanation Fidelity Evaluation**
55. **Explanation Comprehensiveness and Sufficiency Evaluation**
56. **Explanation Sparsity and Connectedness Evaluation**
57. **Explanation Stability Evaluation**
58. **Explanation Uncertainty Evaluation**
59. **Matched-Budget Explainer Benchmark**

## Confidence and Decision Governance

60. **Prediction Probability Calibration**
61. **Platt Scaling Integration**
62. **Isotonic Regression Integration**
63. **Reliability and Calibration Analysis**
64. **Confidence-Interval Estimation**
65. **Low-Confidence Abstention Mechanism**
66. **Selective GNN-to-LLM Escalation**
67. **Fixed Alert-Budget Thresholding**
68. **Investigator Review-Capacity Evaluation**

## AML Knowledge Base Development

69. **AML Knowledge-Corpus Source Definition**
70. **FATF Document Collection**
71. **OFAC Guidance and Sanctions Document Collection**
72. **Virtual-Asset Regulatory Guidance Collection**
73. **Public Enforcement-Case Collection**
74. **Cryptocurrency Laundering-Typology Collection**
75. **Public Threat-Intelligence Report Collection**
76. **Historical Cryptocurrency Crime-Case Collection**
77. **Knowledge-Corpus Licensing and Provenance Audit**
78. **Document Versioning and Checksum Registry**
79. **PDF, HTML and Structured-Document Parsing**
80. **Document Cleaning and Deduplication**
81. **AML-Specific Chunking Strategy**
82. **Page, Section, Jurisdiction and Date Metadata Extraction**
83. **Knowledge-Corpus Quality Validation**

## Retrieval-Augmented Generation Pipeline

84. **Sentence-Transformer Embedding Pipeline**
85. **FAISS Vector Index Development**
86. **ChromaDB Vector Index Alternative**
87. **BM25 Lexical Retrieval Baseline**
88. **Dense Semantic Retrieval Baseline**
89. **Hybrid Lexical-Semantic Retrieval**
90. **Metadata-Filtered Retrieval**
91. **Jurisdiction-Aware Retrieval**
92. **Date- and Version-Aware Retrieval**
93. **Cross-Encoder Reranking**
94. **Prediction-Only Retrieval Query Baseline**
95. **Raw Transaction-Summary Query Baseline**
96. **Graph-Explanation Serialization**
97. **Explanation-Conditioned Structured Query Generation**
98. **Motif-Aware Retrieval Query Generation**
99. **Confidence-Aware Retrieval Query Generation**
100. **Similar Historical-Case Retrieval**
101. **Regulation and Typology Retrieval**
102. **Threat-Intelligence Retrieval**
103. **Retrieval Relevance-Judgment Dataset**
104. **Multi-Annotator Retrieval Evaluation**
105. **Recall@K, Precision@K, MRR and nDCG Evaluation**
106. **Retrieval Query Sensitivity Testing**
107. **Knowledge-Corpus Version Sensitivity Testing**
108. **Explanation-Conditioned Retrieval Benchmark**

## Grounded LLM and Report Generation

109. **Open-Source and API-Based LLM Evaluation**
110. **Prompt and Output-Schema Design**
111. **Structured Investigation-Context Builder**
112. **Prediction–Explanation–Evidence Fusion**
113. **Evidence-Grounded AML Report Generator**
114. **Passage-Level Citation Generation**
115. **Citation-to-Source Verification**
116. **Unsupported-Claim Detection**
117. **Contradiction Detection**
118. **Evidence Sufficiency Classification**
119. **Hallucination Guardrails**
120. **Legal-Conclusion Prevention Rules**
121. **Risk-versus-Proof Language Controls**
122. **Report Regeneration After Evidence Changes**
123. **Citation Precision and Citation Coverage Evaluation**
124. **Unsupported-Claim Rate Evaluation**
125. **Blinded Investigation-Report Assessment**
126. **GNN-Only, LLM-Only and GNN–RAG Comparison**

## Full CETRA-AML Integration

127. **Contrastive Temporal GNN Integration**
128. **Node and Subgraph Detection Integration**
129. **Intrinsic Explanation-Mask Integration**
130. **Calibrated Confidence Integration**
131. **Explanation-to-Retrieval Alignment**
132. **Retrieval-to-Report Integration**
133. **End-to-End CETRA-AML Inference Pipeline**
134. **Machine-Readable Investigation Package Generation**
135. **Batch Case-Processing Pipeline**
136. **Failure Recovery and Audit Logging**
137. **End-to-End Latency and Resource Profiling**

## Investigator Platform

138. **Investigator Dashboard Requirements**
139. **Interactive Transaction-Graph Viewer**
140. **Wallet and Transaction Explorer**
141. **Suspicious Path and Subgraph Highlighting**
142. **Temporal Fund-Flow Visualization**
143. **Model Risk and Confidence Panel**
144. **Explanation Panel**
145. **Retrieved Evidence and Citation Panel**
146. **Similar Historical-Case Panel**
147. **Investigation Report Review and Export**
148. **Analyst Feedback Capture**
149. **Streamlit Dashboard Integration**
150. **Dashboard Usability and Workflow Testing**

## Evaluation and Research Validation

151. **Unified Predictive Evaluation Framework**
152. **PR-AUC and Minority-Class Performance Evaluation**
153. **Temporal Generalization Evaluation**
154. **Rolling-Fold Evaluation**
155. **Inductive Unseen-Entity Evaluation**
156. **Held-Out Laundering-Typology Evaluation**
157. **Cross-Dataset Transfer Evaluation**
158. **Bitcoin-to-Ethereum Stress Evaluation**
159. **Explanation Evaluation Framework**
160. **RAG Retrieval Evaluation Framework**
161. **Generated-Report Evaluation Framework**
162. **Operational Latency and Throughput Evaluation**
163. **Peak RAM and VRAM Evaluation**
164. **Robustness and Adversarial-Camouflage Evaluation**
165. **Fairness and Governance Diagnostics**
166. **Five-Seed Experimental Protocol**
167. **Bootstrap Confidence-Interval Analysis**
168. **Statistical Significance and Effect-Size Analysis**

## Ablation and Comparative Studies

169. **GNN Architecture Benchmark**
170. **Temporal Component Ablation**
171. **Contrastive Pretraining Ablation**
172. **KNN Semantic-View Ablation**
173. **Imbalance-Handling Ablation**
174. **Graph-Augmentation Ablation**
175. **Node-versus-Subgraph Prediction Ablation**
176. **Post-Hoc-versus-Intrinsic Explanation Ablation**
177. **Explanation-Stability-Loss Ablation**
178. **Motif-Consistency-Loss Ablation**
179. **Calibration and Abstention Ablation**
180. **Prediction-Only-versus-Explanation-Conditioned Retrieval Ablation**
181. **Dense-versus-Lexical-versus-Hybrid Retrieval Ablation**
182. **Reranker Ablation**
183. **RAG-versus-No-RAG Report Ablation**
184. **Knowledge-Corpus Source Ablation**
185. **Dashboard-Free Core-System Evaluation**

## Publication and Delivery

186. **Automatic Research Table Generation**
187. **Automatic Figure and Graph Generation**
188. **Failure-Case Catalogue**
189. **Model Card Creation**
190. **Dataset Card Finalization**
191. **Knowledge-Corpus Card Creation**
192. **Responsible-Use Documentation**
193. **Reproducibility Package**
194. **Data-Leakage Audit**
195. **RAG Grounding and Citation Audit**
196. **Research-Claim Audit**
197. **Clean-Environment Reproduction Audit**
198. **Conference-Paper Writing**
199. **Capstone Report Writing**
200. **Final Presentation and Demonstration Preparation**
