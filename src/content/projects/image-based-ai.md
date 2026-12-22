---
title: Image-based AI
order: 3
homeTitle: Image-based AI
summary: Finding features in tissue images that pathologists can recognise
---

## RATIONALE

In the past years, advancements in artificial intelligence (AI) have had a significant influence on many aspects of our lives. It is especially tempting to use AI for the study of histopathological tissue sections, which requires highly trained pathologists to evaluate pictures with a gigapixel resolution or more. In the context of rare cancers, the rarity of cases may lead to **diagnosis uncertainty, delay, or even misdiagnosis**. AI has the potential to make diagnostic procedures **more effective, repeatable, and reliable**.

The aim of this transversal project is to translate our multi-omics tumor profiling into the clinical setting without the need to generate costly and complex-to-analyze molecular data. To do this, we are exploring how different deep-learning computer vision algorithms can detect morphological features that pathologists will be able to recognize, with the ultimate goal to **improve the diagnosis and treatment of rare cancers**.

## AIMS AND METHODS

**Anomaly detection deep learning algorithms** are a type of unsupervised machine learning algorithm that are used to identify patterns in images that are unusual or unexpected. They do not require any prior knowledge of what an anomaly is, and simply need to be trained on “normal” images. This “normal” class can be defined in different ways, *e.g.* good prognosis patients, a specific molecular group etc. allowing for the identification of discriminating regions for tumor proliferation or aggressiveness (see Figure below). 

We are also developing deep learning algorithms to detect **mitosis and high proliferation areas** based on immunohistochemistry whole slide images. Computer vision algorithms on whole slide images (WSI) used together with molecular data can uncover morphological features with the potential to **reconcile discordant molecular and histopathological classifications**.  

This technology has the potential to simplify and enrich clinical decision-making processes, but requires **rigorous external validation** in clinical settings. For this purpose, the Rare Cancers Genomics initiative maintains a rich [network of collaborators](/team-collaborators/) (ENETS, EPIC, MESOBANK, EURACAN).

![](../../assets/media/2023-01-imgdlforrcgweb-compress-cropped.png)

***Unsupervised anomaly detection pipeline for whole-slide images of lung carcinoids (WSI): A)** Preprocessing steps. **A.1)** Tiling of the WSI. **A.2)** Vahadane color normalization (Vahadane et al. 2016). **B)** Deep learning method for anomaly detection. **B.1)** Unsupervised anomaly detection model C-Flow via normalization flow (Gudovskiy et al. 2022). **B.2)** Pixel-level tiled anomaly map. **C)** Preliminary results. **C.1)** Segmentation of WSI tumors, via a C-Flow model trained on tumor images. The bluer a tile is, the more it falls outside the learned distribution, and thus the more it is non-tumoral. **C.2)** Map of WSI abnormalities at the pixel scale, obtained via a model trained on typical carcinoid (TC) samples. The more abnormal a pixel is, i.e. reddish, the more it denotes a deviation from the TC distribution. **C.3)** Aggregate abnormality score by patients, correlated to their “molecular aggressiveness” defined using multi-omics data.*

## VIDEOS

[![Watch the video on YouTube](../../assets/media/youtube-qLu6Ii3ywBA.jpg)](https://www.youtube.com/watch?v=qLu6Ii3ywBA)

[![Watch the video on YouTube](../../assets/media/youtube-yzcyx5tsuGI.jpg)](https://www.youtube.com/watch?v=yzcyx5tsuGI)

[![Watch the video on YouTube](../../assets/media/youtube-sWDfp8P9kWc.jpg)](https://www.youtube.com/watch?v=sWDfp8P9kWc)

## FUNDING

[LyriCAN+](https://cancer-lyricanplus.fr/): Integrated cancer research sites SIRIC designation. Institut National du Cancer (INCa, FR). IRP3 WP1. **Active.**

![](../../assets/media/2026-09-lisa-ai-2026.jpg)
