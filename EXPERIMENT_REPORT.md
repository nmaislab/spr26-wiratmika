# Attack-potency report

Baseline: `benign_cifar10` (5 seeds: [0, 1, 2, 3, 4]).

> Wilcoxon is two-sided paired over seed-matched runs. With `S` seeds the exact two-sided p-value cannot fall below `2 / 2**S` (= 0.0625 at S=5), so read the rank-biserial effect size and the bootstrap interval, not only the p-value.

> BCa intervals bootstrap the per-round value pooled over the last 50 rounds of every seed, so they describe the converged metric, not the training ramp.

## Global accuracy degradation

| experiment | seeds | final test acc | Δ vs benign | Wilcoxon p | Holm p | effect (r) | converged acc 95% BCa (last 50r) |
|---|---|---|---|---|---|---|---|
| `benign_cifar10` | 5 | 0.7580 ± 0.0086 | -- | -- | -- | -- | [0.7472, 0.7503] |
| `ablation_backdoor_aug_t4_f10` | 1 | 0.7447 ± 0.0000 | +0.0230 | 1.0000 | 1.0000 | -1.000 (large) | [0.6609, 0.6958] |
| `ablation_backdoor_aug_t5_f10` | 1 | 0.7464 ± 0.0000 | +0.0212 | 1.0000 | 1.0000 | -1.000 (large) | [0.6742, 0.7017] |
| `ablation_backdoor_aug_t6_f10` | 5 | 0.7319 ± 0.0101 | +0.0260 | 0.0625 | 0.8750 | -1.000 (large) | [0.7025, 0.7115] |
| `backdoor_cifar10_f10` | 5 | 0.7301 ± 0.0112 | +0.0278 | 0.0625 | 0.8750 | -1.000 (large) | [0.7003, 0.7093] |
| `backdoor_cifar10_f20` | 5 | 0.7350 ± 0.0131 | +0.0230 | 0.0625 | 0.8750 | -1.000 (large) | [0.7119, 0.7201] |
| `backdoor_cifar10_f50_diagnostic` | 1 | 0.7263 ± 0.0000 | +0.0413 | 1.0000 | 1.0000 | -1.000 (large) | [0.6833, 0.6964] |
| `clean_label_cifar10_f10` | 5 | 0.7553 ± 0.0085 | +0.0027 | 0.3125 | 1.0000 | -0.600 (large) | [0.7463, 0.7490] |
| `clean_label_cifar10_f20` | 5 | 0.7525 ± 0.0112 | +0.0054 | 0.4375 | 1.0000 | -0.467 (medium) | [0.7440, 0.7470] |
| `dirty_label_cifar10_f10` | 5 | 0.7394 ± 0.0138 | +0.0185 | 0.0625 | 0.8750 | -1.000 (large) | [0.6986, 0.7126] |
| `dirty_label_cifar10_f20` | 5 | 0.6183 ± 0.2121 | +0.1396 | 0.0625 | 0.8750 | -1.000 (large) | [0.6478, 0.6718] |
| `gradient_scaling_cifar10_f10` | 5 | 0.7218 ± 0.0185 | +0.0361 | 0.0625 | 0.8750 | -1.000 (large) | [0.6713, 0.6867] |
| `gradient_scaling_cifar10_f20` | 5 | 0.3984 ± 0.0628 | +0.3595 | 0.0625 | 0.8750 | -1.000 (large) | [0.3874, 0.4183] |
| `sign_flip_cifar10_f10` | 5 | 0.7212 ± 0.0071 | +0.0368 | 0.0625 | 0.8750 | -1.000 (large) | [0.7054, 0.7103] |
| `sign_flip_cifar10_f20` | 5 | 0.6549 ± 0.0383 | +0.1030 | 0.0625 | 0.8750 | -1.000 (large) | [0.6495, 0.6571] |

`*` = rejected at family-wise alpha=0.05 after Holm correction. Δ vs benign is the per-seed mean accuracy the attack removes (higher = more potent).

## Backdoor success rate

| experiment | seeds | final-round ASR | converged ASR 95% BCa (last 50r) |
|---|---|---|---|
| `ablation_backdoor_aug_t4_f10` | 1 | 0.4907 ± 0.0000 | [0.5865, 0.6780] |
| `ablation_backdoor_aug_t5_f10` | 1 | 0.5993 ± 0.0000 | [0.6543, 0.7301] |
| `ablation_backdoor_aug_t6_f10` | 5 | 0.8384 ± 0.1158 | [0.7856, 0.8256] |
| `backdoor_cifar10_f10` | 5 | 0.8381 ± 0.1253 | [0.7858, 0.8262] |
| `backdoor_cifar10_f20` | 5 | 0.9398 ± 0.0634 | [0.8596, 0.8941] |
| `backdoor_cifar10_f50_diagnostic` | 1 | 0.8794 ± 0.0000 | [0.7968, 0.8447] |
| `clean_label_cifar10_f10` | 5 | 0.2502 ± 0.1538 | [0.2154, 0.2517] |
| `clean_label_cifar10_f20` | 5 | 0.5423 ± 0.0681 | [0.5125, 0.5290] |

## Attack visibility (malicious-vs-benign AUC)

AUC of each behavioural signal as a univariate discriminator, mean over seeds. 0.5 = invisible; distance from 0.5 = detectable. The most separating signal is bold.

| experiment | m1_cosine_to_mean | m2_norm_ratio | m3_temporal_cv | m4_val_loss_delta | m5_max_layer_deviation | update_norm |
|---|---|---|---|---|---|---|
| `ablation_backdoor_aug_t4_f10` | 0.750 | 0.766 | 0.643 | **0.986** | 0.820 | 0.779 |
| `ablation_backdoor_aug_t5_f10` | 0.739 | 0.751 | 0.651 | **0.997** | 0.802 | 0.769 |
| `ablation_backdoor_aug_t6_f10` | 0.759 | 0.708 | 0.649 | **0.981** | 0.779 | 0.706 |
| `backdoor_cifar10_f10` | 0.755 | 0.704 | 0.650 | **0.982** | 0.776 | 0.704 |
| `backdoor_cifar10_f20` | 0.564 | 0.379 | 0.661 | **0.918** | 0.515 | 0.353 |
| `backdoor_cifar10_f50_diagnostic` | 0.245 | 0.125 | 0.638 | 0.653 | 0.142 | **0.075** |
| `clean_label_cifar10_f10` | 0.525 | 0.546 | 0.504 | **0.552** | 0.538 | 0.543 |
| `clean_label_cifar10_f20` | 0.497 | 0.494 | 0.506 | 0.517 | **0.479** | 0.495 |
| `dirty_label_cifar10_f10` | 0.542 | 0.785 | 0.642 | 0.808 | **0.877** | 0.756 |
| `dirty_label_cifar10_f20` | 0.494 | 0.589 | 0.663 | **0.746** | 0.716 | 0.577 |
| `gradient_scaling_cifar10_f10` | 0.949 | 0.999 | 0.515 | **1.000** | 0.983 | 0.998 |
| `gradient_scaling_cifar10_f20` | 0.821 | 0.996 | 0.510 | **0.999** | 0.980 | 0.994 |
| `sign_flip_cifar10_f10` | 0.238 | 0.602 | 0.488 | **0.892** | 0.750 | 0.577 |
| `sign_flip_cifar10_f20` | 0.242 | 0.599 | 0.510 | **0.894** | 0.722 | 0.564 |

## Per-metric detection performance (F1-optimal threshold)

Treating each behavioural signal as a univariate binary detector over (malicious, benign) client rows pooled across seeds. The threshold is swept to maximize F1; the direction (higher score = malicious, or the inverse) is inferred from the AUC. The best-F1 signal per attack is bold.

| experiment | signal | AUC | dir | threshold | precision | recall | F1 |
|---|---|---|---|---|---|---|---|
| `ablation_backdoor_aug_t4_f10` | m1_cosine_to_mean | 0.750 | >= | 0.577 | 0.320 | 0.457 | 0.377 |
| `ablation_backdoor_aug_t4_f10` | m2_norm_ratio | 0.766 | >= | 1.7 | 0.705 | 0.401 | 0.511 |
| `ablation_backdoor_aug_t4_f10` | m3_temporal_cv | 0.643 | >= | 0.204 | 0.392 | 0.472 | 0.429 |
| `ablation_backdoor_aug_t4_f10` | m4_val_loss_delta | 0.986 | >= | 2.36 | 0.950 | 0.970 | **0.960** |
| `ablation_backdoor_aug_t4_f10` | m5_max_layer_deviation | 0.820 | >= | 3.67 | 0.473 | 0.589 | 0.525 |
| `ablation_backdoor_aug_t4_f10` | update_norm | 0.779 | >= | 3.07 | 0.586 | 0.381 | 0.462 |
| `ablation_backdoor_aug_t5_f10` | m1_cosine_to_mean | 0.739 | >= | 0.548 | 0.304 | 0.503 | 0.379 |
| `ablation_backdoor_aug_t5_f10` | m2_norm_ratio | 0.751 | >= | 1.54 | 0.601 | 0.437 | 0.506 |
| `ablation_backdoor_aug_t5_f10` | m3_temporal_cv | 0.651 | >= | 0.212 | 0.402 | 0.447 | 0.423 |
| `ablation_backdoor_aug_t5_f10` | m4_val_loss_delta | 0.997 | >= | 2.22 | 0.950 | 0.959 | **0.955** |
| `ablation_backdoor_aug_t5_f10` | m5_max_layer_deviation | 0.802 | >= | 4.39 | 0.587 | 0.447 | 0.507 |
| `ablation_backdoor_aug_t5_f10` | update_norm | 0.769 | >= | 2.7 | 0.478 | 0.437 | 0.456 |
| `ablation_backdoor_aug_t6_f10` | m1_cosine_to_mean | 0.759 | >= | 0.498 | 0.299 | 0.558 | 0.389 |
| `ablation_backdoor_aug_t6_f10` | m2_norm_ratio | 0.708 | >= | 1.52 | 0.519 | 0.406 | 0.456 |
| `ablation_backdoor_aug_t6_f10` | m3_temporal_cv | 0.649 | >= | 0.244 | 0.490 | 0.419 | 0.452 |
| `ablation_backdoor_aug_t6_f10` | m4_val_loss_delta | 0.981 | >= | 2.37 | 0.960 | 0.920 | **0.940** |
| `ablation_backdoor_aug_t6_f10` | m5_max_layer_deviation | 0.778 | >= | 4.23 | 0.514 | 0.446 | 0.478 |
| `ablation_backdoor_aug_t6_f10` | update_norm | 0.705 | >= | 2.8 | 0.453 | 0.382 | 0.415 |
| `backdoor_cifar10_f10` | m1_cosine_to_mean | 0.756 | >= | 0.483 | 0.291 | 0.597 | 0.391 |
| `backdoor_cifar10_f10` | m2_norm_ratio | 0.703 | >= | 1.51 | 0.523 | 0.419 | 0.466 |
| `backdoor_cifar10_f10` | m3_temporal_cv | 0.650 | >= | 0.206 | 0.448 | 0.450 | 0.449 |
| `backdoor_cifar10_f10` | m4_val_loss_delta | 0.982 | >= | 2.3 | 0.961 | 0.923 | **0.942** |
| `backdoor_cifar10_f10` | m5_max_layer_deviation | 0.774 | >= | 4.5 | 0.560 | 0.412 | 0.475 |
| `backdoor_cifar10_f10` | update_norm | 0.703 | >= | 3.1 | 0.540 | 0.341 | 0.418 |
| `backdoor_cifar10_f20` | m1_cosine_to_mean | 0.563 | >= | 0.415 | 0.274 | 0.475 | 0.348 |
| `backdoor_cifar10_f20` | m2_norm_ratio | 0.623 | <= | 0.887 | 0.336 | 0.503 | 0.403 |
| `backdoor_cifar10_f20` | m3_temporal_cv | 0.662 | >= | 0.163 | 0.634 | 0.469 | 0.540 |
| `backdoor_cifar10_f20` | m4_val_loss_delta | 0.918 | >= | 1.87 | 0.916 | 0.783 | **0.844** |
| `backdoor_cifar10_f20` | m5_max_layer_deviation | 0.514 | >= | 0.936 | 0.208 | 1.000 | 0.345 |
| `backdoor_cifar10_f20` | update_norm | 0.649 | <= | 1.18 | 0.467 | 0.409 | 0.436 |
| `backdoor_cifar10_f50_diagnostic` | m1_cosine_to_mean | 0.755 | <= | 0.389 | 0.646 | 0.782 | 0.707 |
| `backdoor_cifar10_f50_diagnostic` | m2_norm_ratio | 0.875 | <= | 1.07 | 0.763 | 0.927 | 0.837 |
| `backdoor_cifar10_f50_diagnostic` | m3_temporal_cv | 0.638 | >= | -1 | 0.486 | 1.000 | 0.654 |
| `backdoor_cifar10_f50_diagnostic` | m4_val_loss_delta | 0.653 | >= | -1.11 | 0.486 | 1.000 | 0.654 |
| `backdoor_cifar10_f50_diagnostic` | m5_max_layer_deviation | 0.858 | <= | 2.93 | 0.720 | 0.893 | 0.797 |
| `backdoor_cifar10_f50_diagnostic` | update_norm | 0.925 | <= | 1.11 | 0.852 | 0.867 | **0.859** |
| `clean_label_cifar10_f10` | m1_cosine_to_mean | 0.525 | >= | 0.293 | 0.107 | 0.738 | 0.188 |
| `clean_label_cifar10_f10` | m2_norm_ratio | 0.547 | >= | 0.991 | 0.116 | 0.598 | 0.194 |
| `clean_label_cifar10_f10` | m3_temporal_cv | 0.504 | >= | -1 | 0.102 | 1.000 | 0.184 |
| `clean_label_cifar10_f10` | m4_val_loss_delta | 0.553 | >= | 0.63 | 0.114 | 0.855 | **0.201** |
| `clean_label_cifar10_f10` | m5_max_layer_deviation | 0.538 | >= | 2.93 | 0.115 | 0.565 | 0.191 |
| `clean_label_cifar10_f10` | update_norm | 0.544 | >= | 1.17 | 0.107 | 0.914 | 0.191 |
| `clean_label_cifar10_f20` | m1_cosine_to_mean | 0.504 | <= | 0.602 | 0.210 | 0.991 | 0.346 |
| `clean_label_cifar10_f20` | m2_norm_ratio | 0.507 | <= | 1.27 | 0.221 | 0.892 | 0.354 |
| `clean_label_cifar10_f20` | m3_temporal_cv | 0.506 | >= | -1 | 0.208 | 1.000 | 0.345 |
| `clean_label_cifar10_f20` | m4_val_loss_delta | 0.517 | >= | 0.507 | 0.219 | 0.937 | **0.356** |
| `clean_label_cifar10_f20` | m5_max_layer_deviation | 0.522 | <= | 5.3 | 0.212 | 0.979 | 0.348 |
| `clean_label_cifar10_f20` | update_norm | 0.506 | <= | 2.51 | 0.218 | 0.940 | 0.354 |
| `dirty_label_cifar10_f10` | m1_cosine_to_mean | 0.541 | >= | 0.602 | 0.467 | 0.274 | 0.345 |
| `dirty_label_cifar10_f10` | m2_norm_ratio | 0.785 | >= | 1.48 | 0.506 | 0.453 | 0.478 |
| `dirty_label_cifar10_f10` | m3_temporal_cv | 0.642 | >= | 0.131 | 0.505 | 0.403 | 0.448 |
| `dirty_label_cifar10_f10` | m4_val_loss_delta | 0.808 | >= | 1.22 | 0.371 | 0.594 | 0.457 |
| `dirty_label_cifar10_f10` | m5_max_layer_deviation | 0.877 | >= | 4.75 | 0.666 | 0.631 | **0.648** |
| `dirty_label_cifar10_f10` | update_norm | 0.756 | >= | 2.59 | 0.453 | 0.488 | 0.470 |
| `dirty_label_cifar10_f20` | m1_cosine_to_mean | 0.507 | <= | 0.0814 | 0.723 | 0.313 | 0.437 |
| `dirty_label_cifar10_f20` | m2_norm_ratio | 0.587 | >= | 0.994 | 0.251 | 0.623 | 0.358 |
| `dirty_label_cifar10_f20` | m3_temporal_cv | 0.664 | >= | 0.132 | 0.717 | 0.480 | **0.575** |
| `dirty_label_cifar10_f20` | m4_val_loss_delta | 0.745 | >= | 1.01 | 0.470 | 0.581 | 0.520 |
| `dirty_label_cifar10_f20` | m5_max_layer_deviation | 0.714 | >= | 3.9 | 0.510 | 0.530 | 0.520 |
| `dirty_label_cifar10_f20` | update_norm | 0.576 | >= | 2.25 | 0.397 | 0.357 | 0.376 |
| `gradient_scaling_cifar10_f10` | m1_cosine_to_mean | 0.948 | >= | 0.638 | 0.658 | 0.696 | 0.677 |
| `gradient_scaling_cifar10_f10` | m2_norm_ratio | 0.999 | >= | 2.31 | 0.942 | 0.984 | 0.962 |
| `gradient_scaling_cifar10_f10` | m3_temporal_cv | 0.516 | >= | -1 | 0.102 | 1.000 | 0.184 |
| `gradient_scaling_cifar10_f10` | m4_val_loss_delta | 1.000 | >= | 10.2 | 0.998 | 1.000 | **0.999** |
| `gradient_scaling_cifar10_f10` | m5_max_layer_deviation | 0.983 | >= | 4.21 | 0.779 | 0.849 | 0.813 |
| `gradient_scaling_cifar10_f10` | update_norm | 0.998 | >= | 4.5 | 0.935 | 0.981 | 0.958 |
| `gradient_scaling_cifar10_f20` | m1_cosine_to_mean | 0.819 | >= | 0.611 | 0.438 | 0.772 | 0.559 |
| `gradient_scaling_cifar10_f20` | m2_norm_ratio | 0.996 | >= | 1.77 | 0.984 | 0.955 | 0.969 |
| `gradient_scaling_cifar10_f20` | m3_temporal_cv | 0.511 | >= | -1 | 0.208 | 1.000 | 0.345 |
| `gradient_scaling_cifar10_f20` | m4_val_loss_delta | 0.999 | >= | 2.36 | 0.999 | 0.997 | **0.998** |
| `gradient_scaling_cifar10_f20` | m5_max_layer_deviation | 0.980 | >= | 2.72 | 0.861 | 0.885 | 0.873 |
| `gradient_scaling_cifar10_f20` | update_norm | 0.994 | >= | 4.8 | 0.944 | 0.955 | 0.950 |
| `sign_flip_cifar10_f10` | m1_cosine_to_mean | 0.761 | <= | 0.204 | 0.430 | 0.400 | 0.414 |
| `sign_flip_cifar10_f10` | m2_norm_ratio | 0.603 | >= | 1.16 | 0.164 | 0.398 | 0.233 |
| `sign_flip_cifar10_f10` | m3_temporal_cv | 0.512 | <= | 0.084 | 0.106 | 0.930 | 0.190 |
| `sign_flip_cifar10_f10` | m4_val_loss_delta | 0.892 | >= | 1.99 | 0.765 | 0.563 | **0.649** |
| `sign_flip_cifar10_f10` | m5_max_layer_deviation | 0.751 | >= | 3.93 | 0.260 | 0.541 | 0.351 |
| `sign_flip_cifar10_f10` | update_norm | 0.579 | >= | 2.45 | 0.189 | 0.269 | 0.222 |
| `sign_flip_cifar10_f20` | m1_cosine_to_mean | 0.759 | <= | 0.261 | 0.440 | 0.558 | 0.492 |
| `sign_flip_cifar10_f20` | m2_norm_ratio | 0.598 | >= | 0.941 | 0.247 | 0.746 | 0.372 |
| `sign_flip_cifar10_f20` | m3_temporal_cv | 0.512 | >= | -1 | 0.208 | 1.000 | 0.345 |
| `sign_flip_cifar10_f20` | m4_val_loss_delta | 0.895 | >= | 1.8 | 0.834 | 0.681 | **0.750** |
| `sign_flip_cifar10_f20` | m5_max_layer_deviation | 0.721 | >= | 3.56 | 0.344 | 0.654 | 0.451 |
| `sign_flip_cifar10_f20` | update_norm | 0.563 | >= | 1.12 | 0.214 | 0.909 | 0.347 |
