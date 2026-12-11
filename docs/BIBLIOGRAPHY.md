# Bibliography

This page lists the main published sources behind this pipeline. The pipeline analyses 4D (3D + time) fluorescence time-lapse recordings of mitochondria in radial glia of living *Xenopus laevis* tadpoles, and it runs as Slurm batch jobs on an HPC cluster. It is not an exhaustive reference list. It covers the biology and imaging work that shaped the design, the image-processing methods used in each stage, the software the pipeline runs or reads, and the tools that were considered but not used. Each entry has a short note on where the project uses the source. Most stages are written in Python. Several Fiji plugins are listed because their methods were followed, but the plugins themselves were not run.

---

## 1. Biological and imaging background

- **Negri E, Fernández V, Borrell V (2025).** MitoLandscape, a semi-automated pipeline for subcellular localization and quantification of mitochondria. *Frontiers in Cell and Developmental Biology* 13: 1668779. https://doi.org/10.3389/fcell.2025.1668779 (code: https://github.com/enricoenne/MitoLandscape)
  Use: the main precedent for radial glia. It supports two-class ilastik pixel classification, and its compartment, geodesic-distance and 0.5 µm process-bin approach is re-implemented in Stage 5B.

- **Rodriguez Salazar MP, et al. (2025).** Mitochondrial fission controls astrocyte morphogenesis and organization in the cortex. *Journal of Cell Biology* 224(10): e202410130. https://doi.org/10.1083/jcb.202410130 (preprint: https://doi.org/10.1101/2024.10.22.619706)
  Use: precedent for building a cell-territory mask from a cytosolic channel and measuring mitochondria only inside it (Stage 3 cell gating).

- **Virga DM, et al. (2024).** Activity-dependent compartmentalization of dendritic mitochondria morphology through local regulation of fusion-fission balance in neurons in vivo. *Nature Communications* 15: 2142. https://doi.org/10.1038/s41467-024-46463-w
  Use: source of the compartment-level mitochondrial occupancy measures adapted in Stage 5B.

- **Bakare AB, et al. (2021).** MitoCellPhe reveals mitochondrial morphologies in single fibroblasts and clustered stem cells. *American Journal of Physiology-Cell Physiology* 321(4): C735-C748. https://doi.org/10.1152/ajpcell.00231.2021
  Use: the mitochondrial shape classes (as applied in MitoLandscape) used for per-object morphology in Stage 5B.

- **Feng MS, Bestman JE (2021).** Imaging mitochondrial dynamics in the *Xenopus* central nervous system (CNS). *Cold Spring Harbor Protocols* 2021(4): pdb.prot106807. https://doi.org/10.1101/pdb.prot106807
  Use: imaging context for in vivo *Xenopus* mitochondrial time-lapse, including photobleaching over a recording.

- **Segos I, et al. (2024).** Impact of photobleaching on quantitative, spatio-temporal, super-resolution imaging of mitochondria in live *C. elegans* larvae. *npj Imaging* 2: 43. https://doi.org/10.1038/s44303-024-00043-1
  Use: precedent for correcting photobleaching in live 4D mitochondrial imaging; also consulted when Stage 3 preprocessing was reviewed.

- **Gros A, et al. (2026).** A quantitative pipeline for whole-mount deep imaging and analysis of multi-layered organoids across scales. *eLife* 14: RP107154. https://doi.org/10.7554/eLife.107154
  Use: precedent for depth-dependent signal loss in thick tissue, which motivates the optional Stage 3 depth-gain correction.

- **Pylvänäinen JW, et al. (2023).** Live-cell imaging in the deep learning era. *Current Opinion in Cell Biology* 85: 102271. https://doi.org/10.1016/j.ceb.2023.102271
  Use: background review of live-cell preprocessing, cited alongside Fast4DReg in the original plan.

---

## 2. Image-processing methods

- **Pylvänäinen JW, et al. (2023).** Fast4DReg – fast registration of 4D microscopy datasets. *Journal of Cell Science* 136(4): jcs260728. https://doi.org/10.1242/jcs.260728 (code: https://github.com/guijacquemet/Fast4DReg)
  Use: Stage 3 drift correction follows its approach. Drift is estimated from projections of the structural channel and the same shifts are applied to the mitochondria channel. The approach was re-implemented in Python; the plugin was not run.

- **Kuglin CD, Hines DC (1975).** The phase correlation image alignment method. *Proceedings of the IEEE International Conference on Cybernetics and Society*, pp. 163-165.
  Use: the phase-correlation method behind Stage 3 drift estimation (through OpenCV).

- **Zack GW, Rogers WE, Latt SA (1977).** Automatic measurement of sister chromatid exchange frequency. *Journal of Histochemistry & Cytochemistry* 25(7): 741-753. https://doi.org/10.1177/25.7.70454
  Use: the Triangle threshold for the Stage 3 cell mask.

- **Miura K (2020).** Bleach correction ImageJ plugin for compensating the photobleaching of time-lapse sequences. *F1000Research* 9: 1494. https://doi.org/10.12688/f1000research.27171.1
  Use: Stage 3 histogram-matching bleach correction across time points.

- **Chaudhry A, Shi R, Luciani DS (2020).** A pipeline for multidimensional confocal analysis of mitochondrial morphology, function, and dynamics in pancreatic β-cells. *American Journal of Physiology-Endocrinology and Metabolism* 318(2): E87-E101. https://doi.org/10.1152/ajpendo.00457.2019
  Use: the Mitochondria Analyzer paper. It is the precedent for the Stage 3 median despeckling and local background (haze) removal.

- **Sternberg SR (1983).** Biomedical image processing. *Computer* 16(1): 22-34. https://doi.org/10.1109/MC.1983.1654163
  Use: the rolling-ball background subtraction named in the original plan and configuration. The built Stage 3 uses a morphological white top-hat of the same radius instead.

- **Weigert M, et al. (2018).** Content-aware image restoration: pushing the limits of fluorescence microscopy. *Nature Methods* 15(12): 1090-1097. https://doi.org/10.1038/s41592-018-0216-7 (CSBDeep: https://github.com/CSBDeep/CSBDeep)
  Use: the percentile-normalisation convention used in the Stage 3 intensity normalisation. CARE restoration itself was considered for future isotropic Z-restoration and was not used.

- **Breiman L (2001).** Random forests. *Machine Learning* 45(1): 5-32. https://doi.org/10.1023/A:1010933404324
  Use: the classifier behind ilastik Pixel Classification (Stage 4A).

- **Vincent L, Soille P (1991).** Watersheds in digital spaces: an efficient algorithm based on immersion simulations. *IEEE Transactions on Pattern Analysis and Machine Intelligence* 13(6): 583-598. https://doi.org/10.1109/34.87344
  Use: the watershed transform behind the Stage 4B seeded 3D watershed, which splits touching mitochondria (through scikit-image).

- **Jaqaman K, et al. (2008).** Robust single-particle tracking in live-cell time-lapse sequences. *Nature Methods* 5(8): 695-702. https://doi.org/10.1038/nmeth.1237
  Use: Stage 5A tracking. It links objects frame to frame and then closes gaps with linear assignment, in the style of this paper and TrackMate.

- **Jonker R, Volgenant A (1987).** A shortest augmenting path algorithm for dense and sparse linear assignment problems. *Computing* 38(4): 325-340. https://doi.org/10.1007/BF02278710
  Use: the class of solver that SciPy's `linear_sum_assignment` uses for the Stage 5A assignment problems.

- **Sethian JA (1996).** A fast marching level set method for monotonically advancing fronts. *Proceedings of the National Academy of Sciences* 93(4): 1591-1595. https://doi.org/10.1073/pnas.93.4.1591
  Use: Stage 5B internal geodesic distance from the cell body (through scikit-fmm).

- **Dijkstra EW (1959).** A note on two problems in connexion with graphs. *Numerische Mathematik* 1: 269-271. https://doi.org/10.1007/BF01386390
  Use: the exact voxel-graph shortest-path fallback for the Stage 5B geodesic distance.

- **Strahler AN (1957).** Quantitative analysis of watershed geomorphology. *Transactions, American Geophysical Union* 38(6): 913-920. https://doi.org/10.1029/TR038i006p00913
  Use: branch (Strahler) order in the Stage 5B arbor reconstruction, following MitoLandscape.

---

## 3. Software

### Run by the pipeline

- **ilastik.** Berg S, et al. (2019). ilastik: interactive machine learning for (bio)image analysis. *Nature Methods* 16(12): 1226-1232. https://doi.org/10.1038/s41592-019-0582-9 (https://www.ilastik.org)
  Use: Stage 4A headless Pixel Classification, which produces the mitochondria probability map.

- **Bio-Formats / bftools.** Linkert M, et al. (2010). Metadata matters: access to image data in the real world. *Journal of Cell Biology* 189(5): 777-782. https://doi.org/10.1083/jcb.201004104 (https://www.openmicroscopy.org/bio-formats/)
  Use: Stages 1-2 scanning and extraction of 4D series (`showinf`, `bfconvert`) to OME-TIFF.

- **OME data model and OME-TIFF.** Goldberg IG, et al. (2005). The Open Microscopy Environment (OME) Data Model and XML file: open tools for informatics and quantitative analysis in biological imaging. *Genome Biology* 6(5): R47. https://doi.org/10.1186/gb-2005-6-5-r47
  Use: the interchange format between stages; voxel size and frame interval are read from the OME-XML header.

- **SlideBook and its Bio-Formats reader.** Intelligent Imaging Innovations (3i). https://www.intelligent-imaging.com/slidebook ; Bio-Formats format notes: https://bio-formats.readthedocs.io/en/latest/formats/3i-slidebook.html
  Use: the native SlideBook 6 reader from 3i, used with Bio-Formats to read the raw `.sld` acquisition files.

- **NumPy.** Harris CR, et al. (2020). Array programming with NumPy. *Nature* 585(7825): 357-362. https://doi.org/10.1038/s41586-020-2649-2
  Use: array computing in every stage.

- **SciPy.** Virtanen P, et al. (2020). SciPy 1.0: fundamental algorithms for scientific computing in Python. *Nature Methods* 17(3): 261-272. https://doi.org/10.1038/s41592-019-0686-2
  Use: `ndimage` filtering, labelling and distance transforms; `linear_sum_assignment` in tracking and benchmarking.

- **scikit-image.** van der Walt S, et al. (2014). scikit-image: image processing in Python. *PeerJ* 2: e453. https://doi.org/10.7717/peerj.453
  Use: Stage 4B seeded watershed and h-maxima seeds.

- **OpenCV.** Bradski G (2000). The OpenCV Library. *Dr. Dobb's Journal of Software Tools*. https://opencv.org
  Use: Stage 3 phase correlation, Triangle threshold and top-hat filtering, plus figure rendering.

- **pandas.** McKinney W (2010). Data structures for statistical computing in Python. *Proceedings of the 9th Python in Science Conference*, pp. 56-61. https://doi.org/10.25080/Majora-92bf1922-00a
  Use: cohort tables and the whole-set description.

- **scikit-fmm.** https://github.com/scikit-fmm/scikit-fmm
  Use: fast-marching geodesic distance in Stage 5B.

- **tifffile.** Gohlke C. https://github.com/cgohlke/tifffile
  Use: reading and writing (OME-)TIFF stacks between stages.

- **Cellpose.** Stringer C, Wang T, Michaelos M, Pachitariu M (2021). Cellpose: a generalist algorithm for cellular segmentation. *Nature Methods* 18(1): 100-106. https://doi.org/10.1038/s41592-020-01018-x ; Stringer C, Pachitariu M (2025). Cellpose3: one-click image restoration for improved cellular segmentation. *Nature Methods* 22(3): 592-599. https://doi.org/10.1038/s41592-025-02595-5
  Use: an optional Stage 4B engine (GPU). It was not used for the reported results; the seeded watershed is the default.

### Workflow and infrastructure

- **Slurm.** Yoo AB, Jette MA, Grondona M (2003). SLURM: Simple Linux Utility for Resource Management. In: *Job Scheduling Strategies for Parallel Processing* (Lecture Notes in Computer Science), pp. 44-60. https://doi.org/10.1007/10968987_3
  Use: all cluster jobs (array jobs for scanning and extraction, per-recording jobs for Stages 3-5).

- **Snakemake.** Mölder F, et al. (2021). Sustainable data analysis with Snakemake. *F1000Research* 10: 33. https://doi.org/10.12688/f1000research.29032.2
  Use: an alternative workflow driver, kept on a separate branch as a cross-check of the bash/Slurm driver.

- **Globus.** Foster I (2011). Globus Online: accelerating and democratizing science through cloud-based services. *IEEE Internet Computing* 15(3): 70-73. https://doi.org/10.1109/MIC.2011.64 (https://www.globus.org)
  Use: transfer of raw acquisition files to cluster storage.

### Fiji plugins whose methods were followed (not run)

- **Fiji.** Schindelin J, et al. (2012). Fiji: an open-source platform for biological-image analysis. *Nature Methods* 9(7): 676-682. https://doi.org/10.1038/nmeth.2019
  Use: the platform behind Fast4DReg, Bleach Correction, TrackMate, SNT and MorphoLibJ, whose methods the Python stages follow.

- **TrackMate.** Tinevez JY, et al. (2017). TrackMate: an open and extensible platform for single-particle tracking. *Methods* 115: 80-90. https://doi.org/10.1016/j.ymeth.2016.09.016 ; Ershov D, et al. (2022). TrackMate 7: integrating state-of-the-art segmentation algorithms into tracking pipelines. *Nature Methods* 19(7): 829-832. https://doi.org/10.1038/s41592-022-01507-1
  Use: Stage 5A follows TrackMate's LAP tracker design and writes TrackMate-readable XML.

- **SNT.** Arshadi C, et al. (2021). SNT: a unifying toolbox for quantification of neuronal anatomy. *Nature Methods* 18(4): 374-377. https://doi.org/10.1038/s41592-021-01105-7
  Use: Stage 5B writes SWC arbor files that SNT can open.

- **MorphoLibJ.** Legland D, Arganda-Carreras I, Andrey P (2016). MorphoLibJ: integrated library and plugins for mathematical morphology with ImageJ. *Bioinformatics* 32(22): 3532-3534. https://doi.org/10.1093/bioinformatics/btw413
  Use: the largest-3D-connected-component step of the Stage 3 cell mask follows it.

---

## 4. Tools considered but not used

- **Omnipose.** Cutler KJ, et al. (2022). *Nature Methods* 19(11): 1438-1448. https://doi.org/10.1038/s41592-022-01639-4 . It was planned as a Stage 4B instance-segmentation alternative to Cellpose.
- **MitoGraph.** Harwig MC, et al. (2018). Methods for imaging mammalian mitochondrial morphology: a prospective on MitoGraph. *Analytical Biochemistry* 552: 81-99. https://doi.org/10.1016/j.ab.2018.02.022 . It was named only as a possible future option for skeleton-level tracking.
- **MitoTNT.** Wang Z, et al. (2023). MitoTNT: mitochondrial temporal network tracking for 4D live-cell fluorescence microscopy data. *PLOS Computational Biology* 19(4): e1011060. https://doi.org/10.1371/journal.pcbi.1011060 . It was named only as a possible future option.
- **MitoSkel.** Zaghbani S, et al. (2025). MitoSkel: AI tool for semantic segmentation and quantification of mitochondria from light microscopy images. *Biomedical Signal Processing and Control* 106: 107762. https://doi.org/10.1016/j.bspc.2025.107762 . It was reviewed as a deep-learning segmentation option.
- **MoDL.** Ding Y, et al. (2025). Mitochondrial segmentation and function prediction in live-cell images with deep learning. *Nature Communications* 16: 743. https://doi.org/10.1038/s41467-025-55825-x . It was reviewed as a deep-learning segmentation option.
- **Nellie.** Lefebvre AEYT, et al. (2025). Nellie: automated organelle segmentation, tracking and hierarchical feature extraction in 2D/3D live-cell microscopy. *Nature Methods* 22(4): 751-763. https://doi.org/10.1038/s41592-025-02612-7 . It was used as a reference point when Stage 3 preprocessing was reviewed.
- **Mitometer.** Lefebvre AEYT, et al. (2021). Automated segmentation and tracking of mitochondria in live-cell time-lapse images. *Nature Methods* 18(9): 1091-1102. https://doi.org/10.1038/s41592-021-01234-z . It was used as a reference point when Stage 3 preprocessing was reviewed.
- **MiNA.** Valente AJ, et al. (2017). A simple ImageJ macro tool for analyzing mitochondrial network morphology in mammalian cell culture. *Acta Histochemica* 119(3): 315-326. https://doi.org/10.1016/j.acthis.2017.03.001 . It was used as a reference point when Stage 3 preprocessing was reviewed.

---

In-code citations (author-year notes next to the parameters and functions they justify) are in `pipeline_config.yaml` and in the docstrings and comments of `scripts/`.
