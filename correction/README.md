# Corrections

Svensson, Gayoso, Yosef and Pachter, [*Bioinformatics* **36**, 3418–3421 (2020)](https://doi.org/10.1093/bioinformatics/btaa169).

**[Supplementary Figure 3](Figure_S3.pdf).** The [notebook](../6.%20Z%20covariance.ipynb) took square roots of the eigenvalues of the standardized covariance matrix before normalizing. Variance explained by principal component $i$ is $\lambda_i/\sum_j\lambda_j$. Squaring the published bar heights and renormalizing recovers these proportions, up to plotting precision. For the Pijuan-Sala logistic-normal model without batch normalization the first component explains **11.82%**, up from the displayed 8.09%. The correction preserves component order and the zero eigenvalue implied by the simplex constraint.

The bars describe principal components, which are combinations of the original latent coordinates. They cannot be assigned to the heatmap columns by sorting. The [reconstructed spectra](spectrum.csv) show the components separately. This calculation follows model fitting and does not change the fitted expression values or loadings.

**Runtime, page 3420.** The [saved timings](timing.csv) and Supplementary Figure 5a give **91.1 minutes on the GPU** and 127.2 minutes on the CPU for ten epochs on 1,949,131 cells. In that run, the GPU and CPU took 2.81 and 3.92 seconds per 1,000 cells, respectively. The text says under an hour on the GPU. The [earlier notebook](https://github.com/pachterlab/SP_2019/blob/3d97fc7e47209c2458e7bc4645f2fcff948f65d8/2.%20Timing%20figures.ipynb) gives 58.4 minutes, which may explain the wording.

**Decoder, pages 3419–3420.** The linear function replaces the network inside the softmax. The normalized mean is $\mathrm{softmax}(zW^T+b)$ for an affine decoder without batch normalization. A negative loading lowers that gene’s score as the corresponding coordinate increases, holding other coordinates fixed. Its normalized expression can increase if other genes’ scores fall faster.

[Reconstruction code](recover.py) · [Original supplement](https://academic.oup.com/bioinformatics/article/36/11/3418/5807606#supplementary-data) · [Timing check](timing.py) · [Timing notebook](../2.%20Timing%20figures.ipynb)
