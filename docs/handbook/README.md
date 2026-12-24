# Course handbook notes

Selman's course notes, in Turkish with English terms, built as "handbooks" (one Markdown file per
chapter, figures in each course's `fig/`). They are background reading for design decisions; the
v1.1 plan's scoring criteria come from the LLM notes (`docs/project/bilge_plan_202612_tr.md` §3).

- Chapter files have no H1; open them on GitHub or in any Markdown viewer with LaTeX support.
- `_duzeltmeler*.md` list corrections made to the original notes; `_erisilemeyen*.md` list sources
  that could not be accessed openly. `ML/_ALL.md` is the whole ML handbook in one file.
- `_docx/` holds the built Word handbooks that exist so far (LLM, ML, NLP).
- `rag/` holds the same notes for AI agents and RAG: a chapter map, chapters with metadata, 2,354 search
  chunks (JSONL) and a search script. Start at [`rag/README.md`](rag/README.md). It is generated: after
  editing a chapter run `python scripts/build_rag.py` in this folder.
- The original course materials and cited papers are not in Git (other people's copyright); they
  are in Drive `adviSU-bilge/handbook/inputs` and `papers` (`docs/project/DRIVE.md`).
- Known gap: `DL/10_unsupervised_self_supervised.md` references `fig/l10_p051_1.png`, which was
  never extracted.

| Course | Folder | Chapters | Most useful for adviSU |
|---|---|---:|---|
| CS 455/555 Large Language Models | [`LLM/`](LLM/) | 14 | Primary source for v1.1: 07 RAG, 10 quantization/serving, 11 SFT/PEFT/DPO, 12 evaluation, 13-14 agents |
| Natural Language Processing | [`NLP/`](NLP/) | 22 | Morphology, text normalization, classical baselines, LLM and alignment chapters |
| Machine Learning | [`ML/`](ML/) | 8 | Evaluation basics, linear models, Bayesian methods |
| Database Systems | [`DB/`](DB/) | 14 | Relational design, SQL, indexes, transactions (backend work) |
| Deep Learning | [`DL/`](DL/) | 7 | Optimization, sequence models, LLM and self-supervised chapters |
| CS 414 Network Science | [`NetSci/`](NetSci/) | 6 | Graph background (not used in v1.1) |
| CS 308 Software Engineering | [`SE/`](SE/) | 8 | Agile/Scrum, requirements, UML, design patterns (sprint process, refactoring) |

## LLM

- [01_word_embeddings](LLM/01_word_embeddings.md)
- [02_bert_encoder](LLM/02_bert_encoder.md)
- [03_self_attention_encoder_layer](LLM/03_self_attention_encoder_layer.md)
- [04_bert_finetuning_hf](LLM/04_bert_finetuning_hf.md)
- [05_gpt_decoder](LLM/05_gpt_decoder.md)
- [06_decoding_llms](LLM/06_decoding_llms.md)
- [07_semantic_search_rag](LLM/07_semantic_search_rag.md)
- [08_prompt_engineering](LLM/08_prompt_engineering.md)
- [09_modern_llm_architectures](LLM/09_modern_llm_architectures.md)
- [10_llm_optimization_turboquant](LLM/10_llm_optimization_turboquant.md)
- [11_fine_tuning_peft_alignment](LLM/11_fine_tuning_peft_alignment.md)
- [12_llm_evaluation](LLM/12_llm_evaluation.md)
- [13_ai_agents_foundations_patterns](LLM/13_ai_agents_foundations_patterns.md)
- [14_mcp_agent_eval_production](LLM/14_mcp_agent_eval_production.md)

## NLP

- [01_week1_intro_nlp_corpora](NLP/01_week1_intro_nlp_corpora.md)
- [02_week2_regular_expressions](NLP/02_week2_regular_expressions.md)
- [03_week2_text_normalization](NLP/03_week2_text_normalization.md)
- [04_week2_text_cleaning](NLP/04_week2_text_cleaning.md)
- [05_week3_edit_distance](NLP/05_week3_edit_distance.md)
- [06_week3_text_analysis_annotation](NLP/06_week3_text_analysis_annotation.md)
- [07_week4_language_models_ngrams](NLP/07_week4_language_models_ngrams.md)
- [08_week4_smoothing_backoff](NLP/08_week4_smoothing_backoff.md)
- [09_week5_text_classification_naive_bayes](NLP/09_week5_text_classification_naive_bayes.md)
- [10_week5_logistic_regression](NLP/10_week5_logistic_regression.md)
- [11_week6_lexical_semantics](NLP/11_week6_lexical_semantics.md)
- [20_week6_vector_semantics_word2vec](NLP/20_week6_vector_semantics_word2vec.md)
- [21_week7_morphology](NLP/21_week7_morphology.md)
- [22_week7_pos_tagging_ner](NLP/22_week7_pos_tagging_ner.md)
- [23_week8_hmm_viterbi](NLP/23_week8_hmm_viterbi.md)
- [24_week8_9_context_free_grammars](NLP/24_week8_9_context_free_grammars.md)
- [25_week9_cky_parsing](NLP/25_week9_cky_parsing.md)
- [26_week11_neural_networks](NLP/26_week11_neural_networks.md)
- [27_week11_transformers](NLP/27_week11_transformers.md)
- [28_week12_large_language_models](NLP/28_week12_large_language_models.md)
- [29_week12_mlm_prompting_alignment](NLP/29_week12_mlm_prompting_alignment.md)
- [30_week13_conversational_agents](NLP/30_week13_conversational_agents.md)

## ML

- [01_week1_introduction](ML/01_week1_introduction.md)
- [02_week2_feature_extraction](ML/02_week2_feature_extraction.md)
- [03_week3_decision_tree](ML/03_week3_decision_tree.md)
- [04_week4_knn](ML/04_week4_knn.md)
- [05_week5_regression](ML/05_week5_regression.md)
- [06_week6_bayesian](ML/06_week6_bayesian.md)
- [07_week7_svm](ML/07_week7_svm.md)
- [08_week8_neural_networks](ML/08_week8_neural_networks.md)

## DB

- [01_giris_dbms](DB/01_giris_dbms.md)
- [02_er_model_temelleri](DB/02_er_model_temelleri.md)
- [03_er_kisitlar](DB/03_er_kisitlar.md)
- [04_er_tasarim_ornekler](DB/04_er_tasarim_ornekler.md)
- [05_relational_model](DB/05_relational_model.md)
- [06_er_to_relational](DB/06_er_to_relational.md)
- [07_relational_algebra](DB/07_relational_algebra.md)
- [08_ra_ornekler_alistirmalar](DB/08_ra_ornekler_alistirmalar.md)
- [09_sql_temel_sorgular](DB/09_sql_temel_sorgular.md)
- [20_data_storage_file_organization](DB/20_data_storage_file_organization.md)
- [21_tree_structured_indexes](DB/21_tree_structured_indexes.md)
- [22_hash_based_indexes](DB/22_hash_based_indexes.md)
- [23_query_optimization](DB/23_query_optimization.md)
- [24_transactions_concurrency_control](DB/24_transactions_concurrency_control.md)

## DL

- [01_introduction](DL/01_introduction.md)
- [02_gradients_and_optimization](DL/02_gradients_and_optimization.md)
- [03_perceptron](DL/03_perceptron.md)
- [04_mlp_and_backpropagation](DL/04_mlp_and_backpropagation.md)
- [08_sequence_modeling](DL/08_sequence_modeling.md)
- [09_large_language_models](DL/09_large_language_models.md)
- [10_unsupervised_self_supervised](DL/10_unsupervised_self_supervised.md)

## NetSci

- [01_week1_introduction_graph_theory](NetSci/01_week1_introduction_graph_theory.md)
- [03_week3_random_networks_centrality](NetSci/03_week3_random_networks_centrality.md)
- [05_week5_power_laws_scale_free](NetSci/05_week5_power_laws_scale_free.md)
- [06_week6_ba_bb_models](NetSci/06_week6_ba_bb_models.md)
- [07_week7_robustness](NetSci/07_week7_robustness.md)
- [09_week9_community_detection](NetSci/09_week9_community_detection.md)

## SE

- [01_software_and_se](SE/01_software_and_se.md)
- [02_managing_process_and_agile](SE/02_managing_process_and_agile.md)
- [03_scrum_and_agile_practices](SE/03_scrum_and_agile_practices.md)
- [04_requirements_engineering](SE/04_requirements_engineering.md)
- [05_use_cases](SE/05_use_cases.md)
- [06_uml_class_modelling](SE/06_uml_class_modelling.md)
- [07_design_patterns](SE/07_design_patterns.md)
- [08_cloud_and_virtualization](SE/08_cloud_and_virtualization.md)
