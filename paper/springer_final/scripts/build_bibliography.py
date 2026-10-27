"""Build the bibliography from individually inspected primary metadata records.

No network, training, inference, or source-evidence mutation is performed.
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def record(
    key: str,
    title: str,
    authors: str,
    year: int,
    venue: str,
    kind: str,
    url: str,
    claim: str,
    doi: str | None = None,
    evidence: str | None = None,
    note: str = "",
    **extra: str,
) -> dict[str, object]:
    """Return a source-verified bibliographic record with a bounded claim role."""
    return dict(
        citation_key=key,
        title=title,
        authors=authors.split(" and "),
        year=year,
        venue=venue,
        publication_type=kind,
        official_url=url,
        doi=doi,
        doi_status="VERIFIED_PRIMARY" if doi else "NOT_ASSERTED",
        verification_source=evidence or url,
        verification_date="2026-10-26",
        status="VERIFIED_PRIMARY_METADATA",
        claim_supported=claim,
        limitation=note,
        retained=True,
        **extra,
    )


RECORDS = [
    record(
        "weber2019elliptic",
        "Anti-Money Laundering in Bitcoin: Experimenting with Graph Convolutional Networks for Financial Forensics",
        "Weber, Mark and Domeniconi, Giacomo and Chen, Jie and Weidele, Daniel Karl I. and Bellei, Claudio and Robinson, Tom and Leiserson, Charles E.",
        2019,
        "KDD Workshop on Anomaly Detection in Finance; arXiv:1908.02591",
        "misc",
        "https://arxiv.org/abs/1908.02591",
        "Original Elliptic transaction-node dataset; LR/RF/MLP/GCN comparison and temporal analysis; RF superiority predates this work.",
        "10.48550/arXiv.1908.02591",
        "https://arxiv.org/pdf/1908.02591",
        "Workshop tutorial; not a new claim that trees can outperform GCN.",
    ),
    record(
        "bellei2024elliptic2",
        "The Shape of Money Laundering: Subgraph Representation Learning on the Blockchain with the Elliptic2 Dataset",
        "Bellei, Claudio and Xu, Muhua and Phillips, Ross and Robinson, Tom and Weber, Mark and Kaler, Tim and Leiserson, Charles E. and {Arvind} and Chen, Jie",
        2024,
        "KDD Workshop on Machine Learning in Finance; arXiv:2404.19109",
        "misc",
        "https://arxiv.org/abs/2404.19109",
        "Elliptic2 predicts subgraph properties; its prediction unit differs from Elliptic transaction-node classification.",
        "10.48550/arXiv.2404.19109",
        "https://arxiv.org/pdf/2404.19109",
        "Workshop version verified; no unverified ACM DOI is invented.",
    ),
    record(
        "kipf2017gcn",
        "Semi-Supervised Classification with Graph Convolutional Networks",
        "Kipf, Thomas N. and Welling, Max",
        2017,
        "International Conference on Learning Representations",
        "inproceedings",
        "https://openreview.net/forum?id=SJU4ayYgl",
        "Normalized graph convolution architecture; local implementation must still be checked for directed normalization and self-loops.",
        evidence="https://arxiv.org/pdf/1609.02907",
        note="Official PDF header establishes ICLR 2017; OpenReview browser challenge prevented live forum inspection.",
    ),
    record(
        "hamilton2017graphsage",
        "Inductive Representation Learning on Large Graphs",
        "Hamilton, William L. and Ying, Rex and Leskovec, Jure",
        2017,
        "Advances in Neural Information Processing Systems",
        "inproceedings",
        "https://proceedings.neurips.cc/paper/2017/hash/5dd9db5e033da9c6fb5ba83c7a7ebea9-Abstract.html",
        "GraphSAGE learns neighborhood aggregation functions with root and neighbor information.",
        evidence="https://papers.nips.cc/paper/6703-inductive-representation-learning-on-large-graphs.pdf",
        note="Author names follow the original paper PDF; current proceedings metadata uses Will Hamilton and Zhitao Ying aliases.",
        volume="30",
    ),
    record(
        "errica2020fair",
        "A Fair Comparison of Graph Neural Networks for Graph Classification",
        "Errica, Federico and Podda, Marco and Bacciu, Davide and Micheli, Alessio",
        2020,
        "International Conference on Learning Representations",
        "inproceedings",
        "https://openreview.net/forum?id=HygDF6NFPB",
        "Fair evaluation requires shared features, model-selection discipline, and structure-agnostic baselines.",
        evidence="https://arxiv.org/pdf/1912.09893",
        note="Graph-classification evidence motivates evaluation design; it is not an Elliptic result.",
    ),
    record(
        "grinsztajn2022trees",
        "Why do tree-based models still outperform deep learning on typical tabular data?",
        "Grinsztajn, Léo and Oyallon, Edouard and Varoquaux, Gaël",
        2022,
        "Advances in Neural Information Processing Systems",
        "inproceedings",
        "https://papers.nips.cc/paper_files/paper/2022/hash/0378c7692da36807bdec87ab043cdadc-Abstract.html",
        "Strong tree baselines are justified when predictive inputs are tabular; superiority remains task-dependent.",
        "10.52202/068431-0037",
        volume="35",
    ),
    record(
        "davis2006pr",
        "The Relationship Between Precision-Recall and ROC Curves",
        "Davis, Jesse and Goadrich, Mark",
        2006,
        "Proceedings of the 23rd International Conference on Machine Learning",
        "inproceedings",
        "https://doi.org/10.1145/1143844.1143874",
        "Precision-recall analysis is informative under skew; PR interpolation and ROC interpolation differ.",
        "10.1145/1143844.1143874",
        "https://ftp.cs.wisc.edu/machine-learning/shavlik-group/davis.icml06.pdf",
        pages="233--240",
    ),
    record(
        "saito2015pr",
        "The Precision-Recall Plot Is More Informative than the ROC Plot When Evaluating Binary Classifiers on Imbalanced Datasets",
        "Saito, Takaya and Rehmsmeier, Marc",
        2015,
        "PLOS ONE",
        "article",
        "https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0118432",
        "PR precision is sensitive to prevalence; reporting ROC alone can obscure positive predictive performance.",
        "10.1371/journal.pone.0118432",
        volume="10",
        number="3",
        pages="e0118432",
    ),
    record(
        "shchur2018pitfalls",
        "Pitfalls of Graph Neural Network Evaluation",
        "Shchur, Oleksandr and Mumme, Maximilian and Bojchevski, Aleksandar and Günnemann, Stephan",
        2018,
        "Relational Representation Learning Workshop at NeurIPS; arXiv:1811.05868",
        "misc",
        "https://arxiv.org/abs/1811.05868",
        "Splits and training choices can change GNN rankings; matched optimization conditions matter.",
        evidence="https://arxiv.org/pdf/1811.05868",
        note="Workshop publication year is 2018; revised arXiv PDF is dated 2019.",
    ),
    record(
        "hu2020ogb",
        "Open Graph Benchmark: Datasets for Machine Learning on Graphs",
        "Hu, Weihua and Fey, Matthias and Zitnik, Marinka and Dong, Yuxiao and Ren, Hongyu and Liu, Bowen and Catasta, Michele and Leskovec, Jure",
        2020,
        "Advances in Neural Information Processing Systems",
        "inproceedings",
        "https://proceedings.neurips.cc/paper_files/paper/2020/hash/fb60d411a5c5b72b2e7d3527cfc84fd0-Abstract.html",
        "Application-specific splits and unified evaluation protocols improve graph benchmark credibility.",
        volume="33",
    ),
    record(
        "huang2023tgb",
        "Temporal Graph Benchmark for Machine Learning on Temporal Graphs",
        "Huang, Shenyang and Poursafaei, Farimah and Danovitch, Jacob and Fey, Matthias and Hu, Weihua and Rossi, Emanuele and Leskovec, Jure and Bronstein, Michael and Rabusseau, Guillaume and Rabbany, Reihaneh",
        2023,
        "Advances in Neural Information Processing Systems",
        "inproceedings",
        "https://proceedings.neurips.cc/paper_files/paper/2023/hash/066b98e63313162f6562b35962671288-Abstract.html",
        "Realistic temporal protocols reveal variable model performance; simple baselines remain useful in dynamic node tasks.",
        "10.52202/075280-0099",
        volume="36",
    ),
    record(
        "zhu2020heterophily",
        "Beyond Homophily in Graph Neural Networks: Current Limitations and Effective Designs",
        "Zhu, Jiong and Yan, Yujun and Zhao, Lingxiao and Heimann, Mark and Akoglu, Leman and Koutra, Danai",
        2020,
        "Advances in Neural Information Processing Systems",
        "inproceedings",
        "https://proceedings.neurips.cc/paper_files/paper/2020/hash/58ae23d878a47004366189884c2f8440-Abstract.html",
        "Neighbor aggregation can fail under heterophily; ego/neighbor separation is one studied design choice.",
        note="This paper does not diagnose heterophily as the cause of CETRA-AML performance differences.",
        volume="33",
    ),
    record(
        "lundberg2017shap",
        "A Unified Approach to Interpreting Model Predictions",
        "Lundberg, Scott M. and Lee, Su-In",
        2017,
        "Advances in Neural Information Processing Systems",
        "inproceedings",
        "https://proceedings.neurips.cc/paper_files/paper/2017/hash/8a20a8621978632d76c43dfd28b67767-Abstract.html",
        "SHAP provides additive feature attribution; attribution does not itself establish laundering causality.",
        volume="30",
    ),
    record(
        "bouthillier2021variance",
        "Accounting for Variance in Machine Learning Benchmarks",
        "Bouthillier, Xavier and Delaunay, Pierre and Bronzi, Mirko and Trofimov, Assya and Nichyporuk, Brennan and Szeto, Justin and Sepahvand, Nazanin Mohammadi and Raff, Edward and Madan, Kanika and Voleti, Vikram and Kahou, Samira Ebrahimi and Michalski, Vincent and Arbel, Tal and Pal, Chris and Varoquaux, Gaël and Vincent, Pascal",
        2021,
        "Proceedings of Machine Learning and Systems",
        "inproceedings",
        "https://proceedings.mlsys.org/paper_files/paper/2021/hash/0184b0cd3cfb185989f858a1d9f5c1eb-Abstract.html",
        "Initialization, sampled data and hyperparameter selection are different sources of benchmark variation.",
        volume="3",
    ),
    record(
        "dwivedi2023benchmarking",
        "Benchmarking Graph Neural Networks",
        "Dwivedi, Vijay Prakash and Joshi, Chaitanya K. and Luu, Anh Tuan and Laurent, Thomas and Bengio, Yoshua and Bresson, Xavier",
        2023,
        "Journal of Machine Learning Research",
        "article",
        "https://www.jmlr.org/papers/v24/22-0567.html",
        "Shared parameter budgets and reproducible infrastructure support fair GNN comparison.",
        note="JMLR landing page and volume index assign 24(43), 2023; PDF masthead has stale 23(2022) metadata. Use final publisher catalog identity.",
        volume="24",
        number="43",
        pages="1--48",
    ),
    record(
        "lu2024gcpal",
        "Graph Contrastive Pre-training for Anti-money Laundering",
        "Lu, Hanbin and Wang, Haosen",
        2024,
        "International Journal of Computational Intelligence Systems",
        "article",
        "https://link.springer.com/article/10.1007/s44196-024-00720-4",
        "GCPAL uses perturbed and KNN graph views, Elliptic and AMLworld, LR/MLP baselines, and five seed repetitions.",
        "10.1007/s44196-024-00720-4",
        note="Chronological access rules were not established by the inspected text; do not infer that its protocol matches this study.",
        volume="17",
        pages="307",
    ),
    record(
        "rossi2020tgn",
        "Temporal Graph Networks for Deep Learning on Dynamic Graphs",
        "Rossi, Emanuele and Chamberlain, Ben and Frasca, Fabrizio and Eynard, Davide and Monti, Federico and Bronstein, Michael",
        2020,
        "arXiv:2006.10637",
        "misc",
        "https://arxiv.org/abs/2006.10637",
        "TGN models timed events with memory and graph operators; snapshot GCN/GraphSAGE results do not cover temporal-memory models.",
        "10.48550/arXiv.2006.10637",
        note="Retained as an arXiv preprint; no unverified archival venue is asserted.",
    ),
    record(
        "palowitch2022graphworld",
        "GraphWorld: Fake Graphs Bring Real Insights for GNNs",
        "Palowitch, John and Tsitsulin, Anton and Mayer, Brandon and Perozzi, Bryan",
        2022,
        "Proceedings of the 28th ACM SIGKDD Conference on Knowledge Discovery and Data Mining",
        "inproceedings",
        "https://doi.org/10.1145/3534678.3539203",
        "Controlled synthetic graph populations show why a few real graphs cannot establish broad architectural generality.",
        "10.1145/3534678.3539203",
        "https://arxiv.org/pdf/2203.00112",
        "ACM fetch returned 403; author camera-ready PDF verifies publisher, title, author list and DOI.",
    ),
    record(
        "gui2022good",
        "GOOD: A Graph Out-of-Distribution Benchmark",
        "Gui, Shurui and Li, Xiner and Wang, Limei and Ji, Shuiwang",
        2022,
        "Advances in Neural Information Processing Systems",
        "inproceedings",
        "https://proceedings.neurips.cc/paper_files/paper/2022/hash/0dc91de822b71c66a7f54fa121d8cbb9-Abstract-Datasets_and_Benchmarks.html",
        "Covariate and concept shifts require different controlled definitions; a temporal AP drop alone does not identify either.",
        "10.52202/068431-0150",
        volume="35",
    ),
    record(
        "agarwal2023evaluating",
        "Evaluating explainability for graph neural networks",
        "Agarwal, Chirag and Queen, Owen and Lakkaraju, Himabindu and Zitnik, Marinka",
        2023,
        "Scientific Data",
        "article",
        "https://www.nature.com/articles/s41597-023-01974-x",
        "Graph explanation accuracy, faithfulness, stability and fairness are different evaluation dimensions.",
        "10.1038/s41597-023-01974-x",
        volume="10",
        pages="144",
    ),
    record(
        "pedregosa2011sklearn",
        "Scikit-learn: Machine Learning in Python",
        "Pedregosa, Fabian and Varoquaux, Gaël and Gramfort, Alexandre and Michel, Vincent and Thirion, Bertrand and Grisel, Olivier and Blondel, Mathieu and Prettenhofer, Peter and Weiss, Ron and Dubourg, Vincent and Vanderplas, Jake and Passos, Alexandre and Cournapeau, David and Brucher, Matthieu and Perrot, Matthieu and Duchesnay, Édouard",
        2011,
        "Journal of Machine Learning Research",
        "article",
        "https://www.jmlr.org/papers/v12/pedregosa11a.html",
        "Scientific software reference for scikit-learn model and metric implementation; exact installed-version behavior is source-checked separately.",
        volume="12",
        pages="2825--2830",
    ),
    record(
        "faber2021groundtruth",
        "When Comparing to Ground Truth is Wrong: On Evaluating GNN Explanation Methods",
        "Faber, Lukas and Moghaddam, Amin K. and Wattenhofer, Roger",
        2021,
        "Proceedings of the 27th ACM SIGKDD Conference on Knowledge Discovery and Data Mining",
        "inproceedings",
        "https://doi.org/10.1145/3447548.3467283",
        "A predictor may not use supposed ground-truth explanatory edges; evaluating explanations requires auditing predictor behavior.",
        "10.1145/3447548.3467283",
        "https://www.research-collection.ethz.ch/entities/publication/b04be997-269e-4e1c-bd89-4cdc5c8a99c3",
        "Publisher fetch returned 403; the authors' institutional published-paper record verifies metadata.",
        pages="332--341",
    ),
    record(
        "you2020designspace",
        "Design Space for Graph Neural Networks",
        "You, Jiaxuan and Ying, Rex and Leskovec, Jure",
        2020,
        "Advances in Neural Information Processing Systems",
        "inproceedings",
        "https://proceedings.neurips.cc/paper_files/paper/2020/hash/c5c3d4fe6b2cc463c7d7ecba17cc9de7-Abstract.html",
        "Architecture and training design vary by task; two families cannot support a universal message-passing conclusion.",
        evidence="https://papers.nips.cc/paper_files/paper/2020/file/c5c3d4fe6b2cc463c7d7ecba17cc9de7-Paper.pdf",
        note="Author name follows the original paper PDF; current proceedings metadata uses Zhitao Ying.",
        volume="33",
    ),
    record(
        "lin2026chronowave",
        "Detecting illicit transactions in bitcoin: a wavelet-temporal graph transformer approach for anti-money laundering",
        "Lin, Ziqian and Luo, Qining and Wu, Dongze and Shen, Jie and Li, Lingying and Nong, Xunyi and Qin, Zhenkai",
        2026,
        "Scientific Reports",
        "article",
        "https://www.nature.com/articles/s41598-025-23901-3",
        "Recent AML work combines wavelet features and temporal graph attention; protocol identity must precede any cross-paper score comparison.",
        "10.1038/s41598-025-23901-3",
        note="Dataset description says stratified 80/10/10; later edge-model comparison says chronological. These statements are not reconciled here. DOI contains 2025 but publication year is 2026.",
        volume="16",
        pages="1548",
    ),
    record(
        "platonov2023characterizing",
        "Characterizing Graph Datasets for Node Classification: Homophily-Heterophily Dichotomy and Beyond",
        "Platonov, Oleg and Kuznedelev, Denis and Babenko, Artem and Prokhorenkova, Liudmila",
        2023,
        "Advances in Neural Information Processing Systems",
        "inproceedings",
        "https://proceedings.neurips.cc/paper_files/paper/2023/hash/01b681025fdbda8e935a66cc5bb6e9de-Abstract-Conference.html",
        "Common homophily statistics have limitations; neighbor-label information cannot be reduced to a single unqualified homophily diagnosis.",
        "10.52202/075280-0025",
        volume="36",
    ),
]


RECORDS.append(
    record(
        "ying2019gnnexplainer",
        "GNNExplainer: Generating Explanations for Graph Neural Networks",
        "Ying, Rex and Bourgeois, Dylan and You, Jiaxuan and Zitnik, Marinka and Leskovec, Jure",
        2019,
        "Advances in Neural Information Processing Systems",
        "inproceedings",
        "https://proceedings.neurips.cc/paper_files/paper/2019/hash/d80b7040b773199015de6d3b4293c8ff-Abstract.html",
        "GNNExplainer learns compact graph/feature masks for model predictions; this does not supply causal laundering ground truth.",
        evidence="https://proceedings.neurips.cc/paper_files/paper/2019/file/d80b7040b773199015de6d3b4293c8ff-Paper.pdf",
        note="Name follows original PDF; current proceedings metadata uses Zhitao Ying.",
        volume="32",
    )
)


def tex(value: str) -> str:
    """Escape verified accented names for portable BibTeX and pdfLaTeX."""
    for old, new in {
        "é": r"{\'e}",
        "ë": r"{\"e}",
        "ü": r"{\"u}",
        "É": r"{\'E}",
        "ö": r"{\"o}",
    }.items():
        value = value.replace(old, new)
    return value


def main() -> None:
    """Write auditable metadata and a matching citation-key bibliography."""
    document = {
        "schema_version": "1.0.0",
        "verification_date": "2026-10-26",
        "scope": "Primary-record metadata and bounded claim relevance, not replication of cited experiments.",
        "references": RECORDS,
    }
    (ROOT / "audits/reference_verification.json").write_text(
        json.dumps(document, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    blocks: list[str] = []
    for item in RECORDS:
        fields = {
            "title": "{" + str(item["title"]) + "}",
            "author": " and ".join(str(x) for x in item["authors"]),
            "year": str(item["year"]),
            "url": str(item["official_url"]),
        }
        if item.get("doi"):
            fields.pop("url")  # Stable primary URL remains in the audit; avoid duplicate links.
        kind = str(item["publication_type"])
        fields[
            "journal" if kind == "article" else "booktitle" if kind == "inproceedings" else "note"
        ] = str(item["venue"])
        for key in ("doi", "volume", "number", "pages"):
            if item.get(key):
                fields[key] = str(item[key])
        blocks.append(
            "@"
            + kind
            + "{"
            + str(item["citation_key"])
            + ",\n"
            + ",\n".join("  " + key + " = {" + tex(value) + "}" for key, value in fields.items())
            + "\n}"
        )
    (ROOT / "source/references.bib").write_text("\n\n".join(blocks) + "\n", encoding="utf-8")
    lines = [
        "# Reference verification",
        "",
        "Verified on 26 October 2026 using primary publisher/proceedings records, author papers, and original arXiv records. All 26 retained entries have verified titles, complete author lists, publication identity, and a bounded manuscript role. Missing DOI values are not invented. This is bibliographic and claim-relevance verification, not replication of the cited experiments.",
        "",
        "The existing manuscript's numbered markers were not reused. The old four-entry BibTeX file was preserved. Original registry PDFs under research_sources/papers are absent in this checkout; no claim of having inspected those local files is made.",
        "",
        "## Verification inventory",
        "",
        "| Key | Verified identity | Primary evidence | Intended claim |",
        "|---|---|---|---|",
    ]
    for item in RECORDS:
        lines.append(
            f"| {item['citation_key']} | {item['title']} ({item['year']}); {item['venue']} | [Primary record]({item['verification_source']}) | {item['claim_supported']} |"
        )
    lines.extend(
        [
            "",
            "## Metadata qualifications",
            "",
            "- Hamilton/GraphSAGE, Ying/GNNExplainer, and You/GraphGym names can differ between original PDFs and updated electronic records. The bibliography uses original paper names consistently; these are author-name aliases, not duplicated publications.",
            "- Dwivedi et al.: final JMLR catalog and volume index identify volume 24, article 43, year 2023; the available PDF retains a stale 2022 masthead. The publisher catalog identity is used, and the discrepancy is retained rather than hidden.",
            "- Lin et al.: the DOI's 2025 suffix does not establish publication year. The publisher explicitly dates publication to 13 January 2026, volume 16, article 1548.",
            "- ACM requests for Faber and GraphWorld returned HTTP 403. The authors' ETH published-paper record and GraphWorld's camera-ready paper establish their archival identities and DOIs.",
            "- OpenReview's live pages presented a browser challenge. Original paper PDFs independently show ICLR 2017 and ICLR 2020 publication identity.",
            "- Do not turn UNKNOWN fields in the related-work matrix into absent-feature claims. No exhaustive priority/first-in-field claim is supported.",
            "",
            "Every retained entry must be cited for its stated role. Remove unused entries from the final upload bibliography rather than padding references.",
        ]
    )
    (ROOT / "audits/reference_verification.md").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )
    print(f"Wrote {len(RECORDS)} independently verified references")


if __name__ == "__main__":
    main()
