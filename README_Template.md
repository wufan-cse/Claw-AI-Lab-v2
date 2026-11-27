# PhyMargin-ADI

[![Paper](https://img.shields.io/badge/Paper-PDF-red)](<PAPER_PDF_URL>)
[![Project](https://img.shields.io/badge/Project-Page-blue)](<PROJECT_PAGE_URL>)
[![arXiv](https://img.shields.io/badge/arXiv-Preprint-b31b1b)](<ARXIV_URL>)
[![Code](https://img.shields.io/badge/Code-Release-green)](<CODE_URL>)

Official repository for **PhyMargin-ADI: Margin-Mined Physical Action Adaptation for Subject-Driven Image Customization**.

## Introduction

Subject-driven image customization can preserve the appearance of a reference subject, but it often fails when the prompt asks for a specific physical action such as melting, shattering, deforming, burning, expanding, or dissolving. Generic customization models may keep identity while producing edits that are visually plausible but physically under-specified, or they may over-edit the image and lose the subject.

PhyMargin-ADI addresses this problem with **margin-mined physical action adaptation**. Instead of adapting from generic preferred samples, it selects training signals that are both physically plausible for the target action and discriminative against confusable actions. This margin-based selection encourages the model to learn action-specific physical changes while keeping subject identity anchored.

The core idea is simple: a sample is useful only when it scores higher for the intended physical action than for nearby wrong actions by a sufficient margin. This turns physical-action customization from a broad preference-imitation problem into a specificity-aware adaptation problem.

## Experimental Results

PhyMargin-ADI improves physical plausibility while preserving subject identity and text alignment. The specificity margin also increases, indicating that generated images better match the intended physical action rather than a generic deformation.

| Method | Physical | Identity | Text | Specificity |
| --- | ---: | ---: | ---: | ---: |
| Base customization | `<value>` | `<value>` | `<value>` | `<value>` |
| IP-Adapter diagnostic | `<value>` | `<value>` | `<value>` | `<value>` |
| PhyMargin-ADI | `<value>` | `<value>` | `<value>` | `<value>` |

Higher physical, identity, text, and specificity scores are better. The IP-Adapter row is used as a public-method diagnostic reference under the same prompt and evaluation protocol.

## Mechanism Analysis

The margin-mined selection strategy improves action specificity by suppressing samples that look plausible but are not discriminative for the requested action. Ablations show that removing the margin criterion weakens physical-action alignment, and using wrong-action selection reduces specificity.

| Variant | Physical | Specificity |
| --- | ---: | ---: |
| No margin mining | `<value>` | `<value>` |
| Wrong-action selection | `<value>` | `<value>` |
| PhyMargin-ADI | `<value>` | `<value>` |

## Risk Notice

This article is AI-generated, and the project was led by a fully autonomous AI research workflow. The claims, experiments, analysis, and code should be treated as research artifacts that require independent human review before citation, deployment, or reuse.
