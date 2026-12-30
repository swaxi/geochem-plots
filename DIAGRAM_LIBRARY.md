# Diagram and normalisation library

Reference list of the classification diagrams (Discrimination/Classification tab, grouped as in its **Group** dropdown) and of the spider-diagram normalisations (Spider tab) of Geochemistry Plotting Tools, in addition to the common normalisations described in the [README](README.md). The same descriptions and references are shown in the tooltips of the plugin.

- 258 diagrams in 44 groups
- 110 normalisations

**Classification field** is the layer field written by **Add Classification Field to Layer**.

## Diagrams


### Exploration / Alteration Vectoring

| Diagram | Reference | Classification field |
|---|---|---|
| Alkali-Alumina Ratios (after Davies & Whitehead, 2006) | Davies J. F. and Whitehead R. E., 2006, Alkali-alumina and MgO-alumina molar ratios of altered and unaltered rhyolites: Exploration and Mining Geology, v. 15, p. 77–90 | `AlkAluRat` |
| Alteration Box Plot (Ferric & Ferrous Fe) | Large, R.R. et al., 2001, The alteration box plot: A simple approach to understanding the relationships between alteration mineralogy and lithogeochemistry associated with VHMS deposits Economic Geology, vol. 96, pp. 957-971. | `AltBox` |
| Alteration Box Plot (Total Fe) | Large, R.R. et al., 2001, The alteration box plot: A simple approach to understanding the relationships between alteration mineralogy and lithogeochemistry associated with VHMS deposits Economic Geology, vol. 96, pp. 957-971. | `AltBox2` |
| Alteration Box Plot AI vs AAAI | Williams, N.C., and Davidson, G.J., 2004, Possible submarine advanced argillic alteration at the Basin Lake prospect, Western Tasmania, Australia: Economic Geology v.99, pp. 987-1002 Large, R.R. et al., 2001, The alteration box plot: A simple approach to understanding the relationship between alteration mineralogy and lithogeochemistry associated with volcanic-hosted massive sulfide deposits: Economic Geology v.96, pp. 957-972 | `AltBoxAIAA` |
| K-Ca-Na Alteration Evaluation Plot | After Warren I., Simmons S. F., and Mauk J. L., Whole-Rock Geochemical Techniques for Evaluating Hydrothermal Alteration, Mass Changes, and Compositional Gradients Associated with Epithermal Au-Ag Mineralization, Economic Geology, v.102, pp.923-948, 2007 | `KCaNaAltEv` |
| K-Ca-Na Alteration Evaluation Plot (Projected from C) | After Warren I., Simmons S. F., and Mauk J. L., Whole-Rock Geochemical Techniques for Evaluating Hydrothermal Alteration, Mass Changes, and Compositional Gradients Associated with Epithermal Au-Ag Mineralization, Economic Geology, v.102, pp.923-948, 2007 | `KCaNaAltE2` |
| K-Rb Alumina Diagram (Bouzari et al, 2022) | Bouzari, F., Lee, R.G., Hart, C.J.R., and van Straaten, B.I. (2022): Porphyry Vectoring Techniques in Advanced Argillic Altered Rocks of British Columbia: Geoscience BC Report 2022-03, MDRU Publication 456, 38 p. | `KRbAlu` |

### Exploration / IOCG Exploration

| Diagram | Reference | Classification field |
|---|---|---|
| IOCG Alteration Diagram (Montreuil et al, 2013) | Montreuil, J.F, Corriveau, L. and Grunsky, E.C. 2013, Compositional data analysis of hydrothermal alteration in IOCG systems, Great Bear magmatic zone, Canada: to each alteration type its own geochemical signature. Geochemistry: Exploration, Environment, Analysis, vol.13, p.229-247 | `IOCAlt` |
| Selwyn Fe Stone Classification (CRC LEME, 2002) | CRC LEME OFR 128. 2002. The geochemical discrimination of mineralised and barren ironstones from the Selwyn Au-Cu Deposit, N.W. Queensland. | `SelFeStoCl` |
| Selwyn Fe Stone Classification - No Cu-Au (CRC LEME, 2002) | CRC LEME OFR 128. 2002. The geochemical discrimination of mineralised and barren ironstones from the Selwyn Au-Cu Deposit, N.W. Queensland. | `SelFeStoC2` |

### Exploration / Mn Exploration

| Diagram | Reference | Classification field |
|---|---|---|
| Mn-Fe-(NiCuCo)10 Ternary Diagram | Kilias et al. 2020. Precipitation of Mn Oxides in Quaternary Microbially Induced Sedimentary Structures (MISS), Cape Vani Paleo-Hydrothermal Vent Field, Milos, Greece. Minerals vol. 10, pp. 536 Bonatti, E.; Kraemer, T.; Rydell, H. Classification and genesis of submarine iron-manganese deposits. In Ferromanganese Deposits of the Ocean Floor; Horn, D.R., Ed.; National Science Foundation: Washington, DC, USA, 1972; pp. 149–165. Conly, A.G.; Scott, S.D.; Bellon, H. Metalliferous manganese oxide mineralization associated with the Boléo Cu-Co-Zn district, Mexico. Econ. Geol. 2011, 106, 1173–1196. Polgári, M.; Hein, J.R.; Vigh, T.; Szabó-Drubina, M.; Fórizs, I.; Bíró, L.; Müller, A.; Tóth, A.L. Microbial processes and the origin of the Úrkút manganese deposit, Hungary. Ore Geol. Rev. 2012, 47, 87–109. | `MnFe10Ter` |

### Exploration / Ni Exploration

| Diagram | Reference | Classification field |
|---|---|---|
| Barren Komatiite MgO vs Ni (Barnes et al, 2004) | Barnes, SJ, Hill, RET, Perring, CS & Dowling, SE, 2004. Lithogeochemical exploration for komatiite-associated Ni-sulfide deposits: strategies and limitations. Mineralogy and Petrology, 82, 259-293. | `BarKomMgoN` |
| Channelised Sheet Flows Ni-Cr vs Ni-Ti (Barnes et al, 2004) | Barnes, SJ, Hill, RET, Perring, CS & Dowling, SE, 2004. Lithogeochemical exploration for komatiite-associated Ni-sulfide deposits: strategies and limitations. Mineralogy and Petrology, 82, 259-293. | `ChaSheFloN` |
| CuPd vs Pd (Karykowski et al, 2017) | Karykowski, B.T. et al., 2017, New insights into the petrogenesis of the Jameson Range layered intrusion and associated Fe-Ti-P-V-PGE-Au mineralisation, West Musgrave Province, Western Australia Miner Deposita, vol. 52, pp. 233-255. Barnes, S.J. et al., 1993, Nickel-Copper Occurrences in the Belleterre-Angliers Belt of the Pontiac Subprovince and the Use of Cu-Pd Ratios in Interpreting Platinum-Group Element Distributions. Economic Geology, vol.88, pp. 1402-1418 | `CupPd` |
| Dunitic Channels Ni-Cr vs Ni-Ti (Barnes et al, 2004) | Barnes, SJ, Hill, RET, Perring, CS & Dowling, SE, 2004. Lithogeochemical exploration for komatiite-associated Ni-sulfide deposits: strategies and limitations. Mineralogy and Petrology, 82, 259-293. | `DunChaNiCr` |
| Komatiite (all facies, S-rich) Ni-Cr vs Ni-Ti (Barnes et al, 2004) | Barnes, SJ, Hill, RET, Perring, CS & Dowling, SE, 2004. Lithogeochemical exploration for komatiite-associated Ni-sulfide deposits: strategies and limitations. Mineralogy and Petrology, 82, 259-293. | `KomNiCrNiT` |
| Komatiite Classification MgO vs FeO (Barnes et al, 2004) | Barnes, SJ, Hill, RET, Perring, CS & Dowling, SE, 2004. Lithogeochemical exploration for komatiite-associated Ni-sulfide deposits: strategies and limitations. Mineralogy and Petrology, 82, 259-293. | `KomClaMgoF` |
| Komatiites Flow Facies Ni-Cr vs Ni-Ti (Barnes et al, 2004) | Barnes, SJ, Hill, RET, Perring, CS & Dowling, SE, 2004. Lithogeochemical exploration for komatiite-associated Ni-sulfide deposits: strategies and limitations. Mineralogy and Petrology, 82, 259-293. | `KomFloFacN` |
| Lava Lakes Layered Sills Ni-Cr vs Ni-Ti (Barnes et al, 2004) | Barnes, SJ, Hill, RET, Perring, CS & Dowling, SE, 2004. Lithogeochemical exploration for komatiite-associated Ni-sulfide deposits: strategies and limitations. Mineralogy and Petrology, 82, 259-293. | `LavLakLayS` |
| Ni vs Cr | Brand N.W. 1999. Element ratios in Nickel Sulphide exploration: vectoring towards ore environments. J. Geochemical Exploration, V67, pp.145-165 | `NiCr` |
| Ni vs MgO | Brand N.W. (2004) Geochemical Expressions of Nickel Sulphide Deposits. AIG Seminar, Advances and Innovations in the Exploration for Nickel Sulphide Deposits, Perth WA, 12 November 2004 | `NiMgo` |
| Thin Spinifex Flows Ni-Cr vs Ni-Ti (Barnes et al, 2004) | Barnes, SJ, Hill, RET, Perring, CS & Dowling, SE, 2004. Lithogeochemical exploration for komatiite-associated Ni-sulfide deposits: strategies and limitations. Mineralogy and Petrology, 82, 259-293. of Nickel Sulphide Deposits. AIG Seminar, Advances and Innovations in the Exploration for Nickel Sulphide Deposits, Perth WA, 12 November 2004 | `ThiSpiFloN` |
| Yilgarn Gossan Cu+Ni | Clema J.M., and Stevens-Oare N.P., 1973. A method for distinguishing nickel gossans from other ironstones on the Yilgarn Shield, Western Australia. J. Geochem. Explor., 2:393-402 | `YilGosCuNi` |
| Yilgarn Gossan Mn+Cr | Clema J.M., and Stevens-Oare N.P., 1973. A method for distinguishing nickel gossans from other ironstones on the Yilgarn Shield, Western Australia. J. Geochem. Explor., 2:393-402 | `YilGosMnCr` |

### Exploration / PGE Exploration

| Diagram | Reference | Classification field |
|---|---|---|
| Ni-Pd vs Cu-Ir (Barnes, 1990) | Barnes, Sarah-Jane., 1990, The use of metal ratios in prospecting for platinum-group element deposits in mafic and ultramafic intrusions. Journal of Geochemical Exploration, v. 37, p. 91-99. | `NiPdCuIr` |
| Ni-Pd vs Cu-Pt (Barnes, 1990) | Sources for the fields are listed in Barnes et al., 1988. Additional sources: Lee 1983, Borthwick and Naldrett, 1984, Naldrett et al., 1986, von Gruenwaldt et al., 1986, Barnes 1987, Lee and Parry, 1988 and Scoates et al., 1988. Barnes, Sarah-Jane., 1990, The use of metal ratios in prospecting for platinum-group element deposits in mafic and ultramafic intrusions. Journal of Geochemical Exploration, v. 37, p. 91-99. | `NiPdCuPt` |
| Ni-Pd vs Cu-Rh (Barnes, 1990) | Sources for the fields are listed in Barnes et al., 1988. Additional sources: Lee 1983, Borthwick and Naldrett, 1984, Naldrett et al., 1986, von Gruenwaldt et al., 1986, Barnes 1987, Lee and Parry, 1988 and Scoates et al., 1988. Barnes, Sarah-Jane., 1990, The use of metal ratios in prospecting for platinum-group element deposits in mafic and ultramafic intrusions. Journal of Geochemical Exploration, v. 37, p. 91-99. | `NiPdCuRh` |
| Pd-Ir vs Ni-Cu (Barnes, 1990) | Sources for the fields are listed in Barnes et al., 1988. Additional sources: Lee 1983, Borthwick and Naldrett, 1984, Naldrett et al., 1986, von Gruenwaldt et al., 1986, Barnes 1987, Lee and Parry, 1988 and Scoates et al., 1988. Barnes, Sarah-Jane., 1990, The use of metal ratios in prospecting for platinum-group element deposits in mafic and ultramafic intrusions. Journal of Geochemical Exploration, v. 37, p. 91-99. | `PdIrNiCu` |
| Pd-Pt vs Ni-Cu (Barnes, 1990) | Sources for the fields are listed in Barnes et al., 1988. Additional sources: Lee 1983, Borthwick and Naldrett, 1984, Naldrett et al., 1986, von Gruenwaldt et al., 1986, Barnes 1987, Lee and Parry, 1988 and Scoates et al., 1988. Barnes, Sarah-Jane., 1990, The use of metal ratios in prospecting for platinum-group element deposits in mafic and ultramafic intrusions. Journal of Geochemical Exploration, v. 37, p. 91-99. | `PdPtNiCu` |
| Pd-Rh vs Ni-Cu (Barnes, 1990) | Sources for the fields are listed in Barnes et al., 1988. Additional sources: Lee 1983, Borthwick and Naldrett, 1984, Naldrett et al., 1986, von Gruenwaldt et al., 1986, Barnes 1987, Lee and Parry, 1988 and Scoates et al., 1988. Barnes, Sarah-Jane., 1990, The use of metal ratios in prospecting for platinum-group element deposits in mafic and ultramafic intrusions. Journal of Geochemical Exploration, v. 37, p. 91-99. | `PdRhNiCu` |

### Exploration / Porphyry Cu Exploration

| Diagram | Reference | Classification field |
|---|---|---|
| PCD Alteration Diagram (Large, 2025) | Large, R.R. 2025. Simple graphical tools to understand the relationship between alteration mineralogy, alteration facies and copper grades in porphyry copper deposits. Ore Geology Reviews 182. | `PCDAlt` |
| Porphyry Prospectivity Diagram (Ahmed et al., 2019) | Ahmed et al., 2019 Assessing copper fertility of intrusive rocks using field portable X-ray fluorescence (pXRF) data. Geochemistry: Exploration, Environment, Analysis. Vol. 20, pp. 81-97. | `PorPro` |

### Exploration / Porphyry Cu Exploration / Adakites

| Diagram | Reference | Classification field |
|---|---|---|
| (LaSm)n vs (DyYb)n | Richards et al., 2012, High Sr/Y Magmas Reflect Arc Maturity, High Magmatic Water Content, and Porphyry Cu +/- Mo +/- Au Potential: Examples from the Tethyan Arcs of Central and Eastern Iran and Western Pakistan, Economic Geology, v.107, pp. 310, Fig 9b | `NN` |
| Eu(n)Eu vs SiO2 | Richards et al., 2012, High Sr/Y Magmas Reflect Arc Maturity, High Magmatic Water Content, and Porphyry Cu +/- Mo +/- Au Potential: Examples from the Tethyan Arcs of Central and Eastern Iran and Western Pakistan, Economic Geology, v.107, pp. 310, Fig 9a | `EueSio` |
| LaYb vs SiO2 | Richards et al., 2012, High Sr/Y Magmas Reflect Arc Maturity, High Magmatic Water Content, and Porphyry Cu +/- Mo +/- Au Potential: Examples from the Tethyan Arcs of Central and Eastern Iran and Western Pakistan, Economic Geology, v.107, pp. 310, Fig 9f | `LaySio` |
| LaYb vs Yb | Richards et al., 2012, High Sr/Y Magmas Reflect Arc Maturity, High Magmatic Water Content, and Porphyry Cu +/- Mo +/- Au Potential: Examples from the Tethyan Arcs of Central and Eastern Iran and Western Pakistan, Economic Geology, v.107, pp. 310, Fig 9d | `LayYb` |
| SrY vs SiO2 | Richards et al., 2012, High Sr/Y Magmas Reflect Arc Maturity, High Magmatic Water Content, and Porphyry Cu +/- Mo +/- Au Potential: Examples from the Tethyan Arcs of Central and Eastern Iran and Western Pakistan, Economic Geology, v.107, pp. 310, Fig 9e | `SrySio` |
| SrY vs Y | Richards et al., 2012, High Sr/Y Magmas Reflect Arc Maturity, High Magmatic Water Content, and Porphyry Cu +/- Mo +/- Au Potential: Examples from the Tethyan Arcs of Central and Eastern Iran and Western Pakistan, Economic Geology, v.107, pp. 310, Fig 9c | `SryY` |

### Exploration / Porphyry Cu Exploration / Regional Assessment

| Diagram | Reference | Classification field |
|---|---|---|
| Sr-Y v SiO2 (Cohen et al, 2010 mod after Rohrlach & Loucks, 2005) | Diagram from Cohen et al. (2010) after Rohrlach, B.D. and Loucks, R.R. (2005). Cohen et al., 2010. Major advances in exploration geochemistry, 1998-2007. Geochemistry: Exploration, Environment, Analysis, vol. 10, pp. 3-16 Rohrlach, B.D. and Loucks, R.R. 2005. Multi-million-year cyclic ramp-up of volatiles in a lower crustal magma reservoir trapped below the Tampakan copper-gold deposit by Mio-Pliocene crustal compression in the southern Philippines. In: PORTER, T.M. (ed.) Super porphyry copper and gold deposits. A global perspective. PGC Publishing, Perth, vol. 2, 270p. | `SrYVSio` |
| Sr-Y vs SiO2 (Loucks, 2014) | Diagram from Cohen et al. (2010) after Rohrlach, B.D. and Loucks, R.R. (2005). Cohen et al., 2010. Major advances in exploration geochemistry, 1998-2007. Geochemistry: Exploration, Environment, Analysis, vol. 10, pp. 3-16 Rohrlach, B.D. and Loucks, R.R. 2005. Multi-million-year cyclic ramp-up of volatiles in a lower crustal magma reservoir trapped below the Tampakan copper-gold deposit by Mio-Pliocene crustal compression in the southern Philippines. In: PORTER, T.M. (ed.) Super porphyry copper and gold deposits. A global perspective. PGC Publishing, Perth, vol. 2, 270p. | `SrYSio2` |

### Exploration / Porphyry Cu Exploration / Scott Halley

| Diagram | Reference | Classification field |
|---|---|---|
| Al-K-Mg Ternary Plot | Using ME_MS61 or ME-ICP61 to characterise alteration in porphyry Cu and epithermal systems (Scott Halley, 2016) | `AlKMgTer` |
| Ca-Fe-S Ternary Plot | Using ME_MS61 or ME-ICP61 to characterise alteration in porphyry Cu and epithermal systems (Scott Halley, 2016) | `CaFeSTer` |
| Fe vs S with Pyrite Line | Using ME_MS61 or ME-ICP61 to characterise alteration in porphyry Cu and epithermal systems (Scott Halley, 2016) | `FeSPyrLin` |
| VSc vs Sc | Halley, S. (2020) Mapping magmatic and hydrothermal processes from routine exploration geochemical analyses. Economic Geology v. 115(3) | `VscSc` |

### Exploration / Skarn Exploration

| Diagram | Reference | Classification field |
|---|---|---|
| Chemical-Siliciclastic Rocks 12-part subcomposition (Ordonez-Calderon et al, 2017) | Ordóñez-Calderón, J.C., Gelcich, S., Fiaz, F., 2017. Lithogeochemistry and chemostratigraphy of the Rosemont Cu-Mo-Ag skarn deposit, SE Tucson Arizona: A simplicial geometry approach. Journal of Geochemical Exploration 180, 35-51. | `CheSilRoc1` |
| Chemical-Siliciclastic Rocks 14-part subcomposition (Ordonez-Calderon et al, 2017) | Ordóñez-Calderón, J.C., Gelcich, S., Fiaz, F., 2017. Lithogeochemistry and chemostratigraphy of the Rosemont Cu-Mo-Ag skarn deposit, SE Tucson Arizona: A simplicial geometry approach. Journal of Geochemical Exploration 180, 35-51. | `CheSilRoc2` |
| Chemical-Siliciclastic Rocks 18-part subcomposition (Ordonez-Calderon et al, 2017) | Ordóñez-Calderón, J.C., Gelcich, S., Fiaz, F., 2017. Lithogeochemistry and chemostratigraphy of the Rosemont Cu-Mo-Ag skarn deposit, SE Tucson Arizona: A simplicial geometry approach. Journal of Geochemical Exploration 180, 35-51. | `CheSilRoc3` |
| Chemical-Siliciclastic Rocks 9-part subcomposition (Ordonez-Calderon et al, 2017) | Ordóñez-Calderón, J.C., Gelcich, S., Fiaz, F., 2017. Lithogeochemistry and chemostratigraphy of the Rosemont Cu-Mo-Ag skarn deposit, SE Tucson Arizona: A simplicial geometry approach. Journal of Geochemical Exploration 180, 35-51. | `CheSilRoc9` |

### Exploration / VHMS Exploration

| Diagram | Reference | Classification field |
|---|---|---|
| Felsic Volcanic Fertility Plot La-Yb vs Yb (Hart et al, 2004) | Hart et al. 2004 Trace Element Geochemistry and Petrogenesis of Felsic Volcanic Rocks Associated With Volcanogenic Massive Cu-Zn-Pb Sulfide Deposits. Economic Geology, Vol. 99, pp. 1003-1013 Normalisation values are from Nakamura, N. (1974) Determination of REE, Ba, Mg, Na and K in carbonaceous and ordinary chondrites, Geochim. Cosmochim. Acta. vol. 38, pp. 757-775. | `FelVolFerL` |
| Rhyolite fertility Zr vs Y  (Lesher et al, 1986) | Original from Lesher et al., 1986, Canadian Journal of Earth Sciences vol. 23, pp. 222-237. Modified by Lentz, D.R., 1998, Ore Geology Reviews, vol. 12, pp. 289-327 | `RhyFerZrY` |

### Metamorphic / ACF

| Diagram | Reference | Classification field |
|---|---|---|
| Amphibolite Facies (Ferric & Ferrous Fe) | Best, Myron G. Igneous and Metamorphic Petrology. Malden, MA : Blackwell Publishers, 2002. (1985) | `AmpFac` |
| Amphibolite Facies (Total Fe) | Best, Myron G. Igneous and Metamorphic Petrology. Malden, MA : Blackwell Publishers, 2002. (1985) | `AmpFac2` |
| Blueschist Facies (Ferric & Ferrous Fe) | Best, Myron G. Igneous and Metamorphic Petrology. Malden, MA : Blackwell Publishers, 2002. (1985) | `BluFac` |
| Blueschist Facies (Total Fe) | Best, Myron G. Igneous and Metamorphic Petrology. Malden, MA : Blackwell Publishers, 2002. (1985) | `BluFac2` |
| Granulite Facies (Ferric & Ferrous Fe) | Best, Myron G. Igneous and Metamorphic Petrology. Malden, MA : Blackwell Publishers, 2002. (1985) | `GraFac` |
| Granulite Facies (Total Fe) | Best, Myron G. Igneous and Metamorphic Petrology. Malden, MA : Blackwell Publishers, 2002. (1985) | `GraFac2` |
| Greenschist Facies (Ferric & Ferrous Fe) | Best, Myron G. Igneous and Metamorphic Petrology. Malden, MA : Blackwell Publishers, 2002. (1985) | `GreFac` |
| Greenschist Facies (Total Fe) | Best, Myron G. Igneous and Metamorphic Petrology. Malden, MA : Blackwell Publishers, 2002. (1985) | `GreFac2` |
| Prehnite Pumpellyite Facies (Ferric & Ferrous Fe) | Best, Myron G. Igneous and Metamorphic Petrology. Malden, MA : Blackwell Publishers, 2002. (1985) | `PrePumFac` |
| Prehnite Pumpellyite Facies (Total Fe) | Best, Myron G. Igneous and Metamorphic Petrology. Malden, MA : Blackwell Publishers, 2002. (1985) | `PrePumFac2` |
| Zeolite Facies (Ferric & Ferrous Fe) | Best, Myron G. Igneous and Metamorphic Petrology. Malden, MA : Blackwell Publishers, 2002. (1985) | `ZeoFac` |
| Zeolite Facies (Total Fe) | Best, Myron G. Igneous and Metamorphic Petrology. Malden, MA : Blackwell Publishers, 2002. (1985) | `ZeoFac2` |

### Mineral Chemistry / Diamond Indicators / Chromite

| Diagram | Reference | Classification field |
|---|---|---|
| Cr2O3 vs MgO in Chromites | Skinner et al., Lithos 76 (2004) 233-259 | `Cr2MgoInCh` |
| Cr2O3 vs TiO2 in Chromites | Skinner et al., Lithos 76 (2004) 233-259 | `Cr2TioInCh` |

### Mineral Chemistry / Diamond Indicators / Diopside

| Diagram | Reference | Classification field |
|---|---|---|
| Diamond Al-Cr-Na | Crabtree D., An overview of the Ontario Geological Survey's KIM database: Interpretation of Chromite and Cr-diopside Data from Regional Surveys, Indicator mineral methods in mineral exploration Proceedings of a short course presented by: Prospectors and developers Association of Canada, March 2003, Toronto, Canada | `DiaAlCrNa` |
| Na2O vs Ca(Ca+Mg) | Crabtree D., An overview of the Ontario Geological Survey's KIM database: Interpretation of Chromite and Cr-diopside Data from Regional Surveys, Indicator mineral methods in mineral exploration Proceedings of a short course presented by: Prospectors and developers Association of Canada, March 2003, Toronto, Canada | `Na2Ca` |

### Mineral Chemistry / Diamond Indicators / Garnet

| Diagram | Reference | Classification field |
|---|---|---|
| Garnet CaO Content-Diamond Stability | Grutter et al., 2003, Lithos 77 (2004) p841-857, Grutter et al., 2006, Jour Pet 47, 801-820 | `GarCaoConD` |
| Garnet G# classification High TiO2 | Grutter et al., 2003, Lithos 77 (2004) p841-857, Grutter et al., 2006, Jour Pet 47, 801-820 | `GarGClaHig` |
| Garnet G# classification Low TiO2 | Grutter et al., 2003, Lithos 77 (2004) p841-857, Grutter et al., 2006, Jour Pet 47, 801-820 | `GarGClaLow` |
| TiO2 vs Cr2O3 in Cr-poor garnets | Schultze D. J., 1999 Explor. Mining Geol., Vol. 6, No. 4, pp. 349-366, 1997 | `TioCr2InCr` |
| TiO2 vs Mg# (Ferric & Ferrous Fe) | Grutter et al., Lithos 77 (2004) 841-857 | `TioMg` |
| TiO2 vs Mg# (Total Fe) | Grutter et al., Lithos 77 (2004) 841-857 | `TioMg2` |
| TiO2 vs Na2O | Schultze D. J., 1999 Explor. Mining Geol., Vol. 6, No. 4, pp. 349-366, 1997 | `TioNa2` |

### Mineral Chemistry / Diamond Indicators / Ilmenite

| Diagram | Reference | Classification field |
|---|---|---|
| Cr2O3 vs MgO for ilmenites | Skinner et al., Lithos 76 (2004) 233-259 | `Cr2MgoIlm` |

### Mineral Chemistry / IOCG

| Diagram | Reference | Classification field |
|---|---|---|
| Iron Oxide Ca+Al+Mn vs Ti+V (Dupuis & Beaudoin, 2011) | Fig. 6., Dupuis and Beaudoin, 2011. Discriminant diagrams for iron oxide trace element fingerprinting of mineral deposit types. Mineralium Deposita vol. 46, pp. 319-335 | `IroOxiCaAl` |

### Mineral Chemistry / UTAS LA-ICPMS

| Diagram | Reference | Classification field |
|---|---|---|
| Au Solubility in Pyrite (Reich et al, 2005) | Reich, M., Kesler, S.E., Utsunomiya, S., Palenik, C.S., Chryssoulis, S.L., and Ewing, R.C.; 2005, Solubility of Gold in Arsenian Pyrite, Geochimica and Cosmochimica Acta, v.69, p.2781-2786 | `AuSolInPyr` |

### Molar Ratio / Element Ratio (GER) / Basaltic Composition

| Diagram | Reference | Classification field |
|---|---|---|
| Olivine Control Diagram | Barnes S.J., Hill R.E.T., Perring C.S., Dowling S.E., Lithological exploration for komatiite-associated Ni-sulphide deposits: strategies and limitations, Mineralogy and petrology (2004) 82:259-293 | `OliCon` |

### Molar Ratio / Element Ratio (GER) / Feldspar

| Diagram | Reference | Classification field |
|---|---|---|
| Albite NaK-K Control Diagram | Stanley, C.R. 2017. Molar Element Ratio Analysis of Lithogeochemical Data: A Toolbox for Use in Mineral Exploration and Mining, Exploration 2017: Integrating the Geosciences: the Challenge of Discovery. Decennial Mineral Exploration Conference. Toronto, Oct. Paper 33, pp. 471-494. | `AlbNakKCon` |
| Albite NaK-Na Control Diagram | Stanley, C.R. 2017. Molar Element Ratio Analysis of Lithogeochemical Data: A Toolbox for Use in Mineral Exploration and Mining, Exploration 2017: Integrating the Geosciences: the Challenge of Discovery. Decennial Mineral Exploration Conference. Toronto, Oct. Paper 33, pp. 471-494. | `AlbNakNaCo` |
| Alkali Feldspar NaK-FeMg Control Diagram | Stanley, C.R. 2017. Molar Element Ratio Analysis of Lithogeochemical Data: A Toolbox for Use in Mineral Exploration and Mining, Exploration 2017: Integrating the Geosciences: the Challenge of Discovery. Decennial Mineral Exploration Conference. Toronto, Oct. Paper 33, pp. 471-494. | `AlkFelNakF` |
| Alkali Feldspar NaK-Si Control Diagram | Stanley, C.R. 2017. Molar Element Ratio Analysis of Lithogeochemical Data: A Toolbox for Use in Mineral Exploration and Mining, Exploration 2017: Integrating the Geosciences: the Challenge of Discovery. Decennial Mineral Exploration Conference. Toronto, Oct. Paper 33, pp. 471-494. | `AlkFelNakS` |
| Chl-Mus-KFeld-Biot Control Diagram | Stanley, C.R. 2017. Molar Element Ratio Analysis of Lithogeochemical Data: A Toolbox for Use in Mineral Exploration and Mining, Exploration 2017: Integrating the Geosciences: the Challenge of Discovery. Decennial Mineral Exploration Conference. Toronto, Oct. Paper 33, pp. 471-494. | `ChlMusKfeB` |
| Feldspar Na-K Control Diagram | Stanley C. R., and Madeisky H. E., 1996 Lithogeochemical Exploration for Metasomatic Zones Associated with Hydrothermal Mineral Deposits Using Pearce Element Ratio Analysis | `FelNaKCon` |

### Molar Ratio / Element Ratio (GER) / Ultramafic

| Diagram | Reference | Classification field |
|---|---|---|
| Hydration & Carbonation of Ultramafic Rocks | Stanley C. R., and Madeisky H. E., 1996 Lithogeochemical Exploration for Metasomatic Zones Associated with Hydrothermal Mineral Deposits Using Pearce Element Ratio Analysis | `HydCarUltR` |

### Molar Ratio / Element Ratio (PER) / Nb / Basaltic Composition

| Diagram | Reference | Classification field |
|---|---|---|
| Basalt Control Diagram Nb (Ferrous & Ferric Fe) | Theoretical basis for PER diagrams is described in Stanley C. R., and Madeisky H. E., 1996 Lithogeochemical Exploration for Metasomatic Zones Associated with Hydrothermal Mineral Deposits Using Pearce Element Ratio Analysis | `BasConNb` |
| Basalt Control Diagram Nb (Total Fe) | Stanley C. R., and Madeisky H. E., 1996 Lithogeochemical Exploration for Metasomatic Zones Associated with Hydrothermal Mineral Deposits Using Pearce Element Ratio Analysis | `BasConNb2` |

### Molar Ratio / Element Ratio (PER) / Nb / Carbonate

| Diagram | Reference | Classification field |
|---|---|---|
| Carbonate Ca vs CO2 (Nb) | Stanley C. R., and Madeisky H. E., 1996 Lithogeochemical Exploration for Metasomatic Zones Associated with Hydrothermal Mineral Deposits Using Pearce Element Ratio Analysis | `CarCaCO2` |
| Carbonate Fe vs CO2 (Nb) | Stanley C. R., and Madeisky H. E., 1996 Lithogeochemical Exploration for Metasomatic Zones Associated with Hydrothermal Mineral Deposits Using Pearce Element Ratio Analysis | `CarFeCO2` |
| Carbonate Mg vs CO2 (Nb) | Stanley C. R., and Madeisky H. E., 1996 Lithogeochemical Exploration for Metasomatic Zones Associated with Hydrothermal Mineral Deposits Using Pearce Element Ratio Analysis | `CarMgCO2` |
| Carbonate Mn vs CO2 (Nb) | Stanley C. R., and Madeisky H. E., 1996 Lithogeochemical Exploration for Metasomatic Zones Associated with Hydrothermal Mineral Deposits Using Pearce Element Ratio Analysis | `CarMnCO2` |

### Molar Ratio / Element Ratio (PER) / Nb / Feldspar

| Diagram | Reference | Classification field |
|---|---|---|
| AB control (Nb) Proj from K & Ca Feld | Theoretical basis for PER diagrams is described in Theoretical basis for PER diagrams is described in Stanley C. R., and Madeisky H. E., 1996 Lithogeochemical Exploration for Metasomatic Zones Associated with Hydrothermal Mineral Deposits Using Pearce Element Ratio Analysis | `ABConProKC` |
| AB vs KF Diagram (Nb) | Stanley C. R., and Madeisky H. E., 1996 Lithogeochemical Exploration for Metasomatic Zones Associated with Hydrothermal Mineral Deposits Using Pearce Element Ratio Analysis | `ABKF` |
| AF Control (Nb) Proj from Ca Feld | Theoretical basis for PER diagrams is described in Stanley C. R., and Madeisky H. E., 1996 Lithogeochemical Exploration for Metasomatic Zones Associated with Hydrothermal Mineral Deposits Using Pearce Element Ratio Analysis | `AFConProCa` |
| Albite Control (Nb) Na vs Al No Proj | Theoretical basis for PER diagrams is described in Stanley C. R., and Madeisky H. E., 1996 Lithogeochemical Exploration for Metasomatic Zones Associated with Hydrothermal Mineral Deposits Using Pearce Element Ratio Analysis | `AlbConNaAl` |
| Alkali Feldspar Control (Nb) No Proj | Theoretical basis for PER diagrams is described in Stanley C. R., and Madeisky H. E., 1996 Lithogeochemical Exploration for Metasomatic Zones Associated with Hydrothermal Mineral Deposits Using Pearce Element Ratio Analysis | `AlkFelConN` |
| AN Control (Nb) Proj from K & Na Feld | Theoretical basis for PER diagrams is described in Stanley C. R., and Madeisky H. E., 1996 Lithogeochemical Exploration for Metasomatic Zones Associated with Hydrothermal Mineral Deposits Using Pearce Element Ratio Analysis | `ANConProKN` |
| Anorthite Control (Nb) No Proj, Al-Ca Adjust | Stanley C. R., and Madeisky H. E., 1996 Lithogeochemical Exploration for Metasomatic Zones Associated with Hydrothermal Mineral Deposits Using Pearce Element Ratio Analysis | `AnoConNoPr` |
| Anorthite Control Diagram (Nb) | Stanley C. R., and Madeisky H. E., 1996 Lithogeochemical Exploration for Metasomatic Zones Associated with Hydrothermal Mineral Deposits Using Pearce Element Ratio Analysis | `AnoCon` |
| Feldspar Control (Nb) Ca, Na K Feld No Proj | Theoretical basis for PER diagrams is described in Stanley C. R., and Madeisky H. E., 1996 Lithogeochemical Exploration for Metasomatic Zones Associated with Hydrothermal Mineral Deposits Using Pearce Element Ratio Analysis | `FelConCaNa` |
| FS Control (Nb) Ca, Na, K Feld, Al-Ca Adjust | Theoretical basis for PER diagrams is described in Stanley C. R., and Madeisky H. E., 1996 Lithogeochemical Exploration for Metasomatic Zones Associated with Hydrothermal Mineral Deposits Using Pearce Element Ratio Analysis | `FSConCaNaK` |
| KS Control (Nb) Proj from Ca & Na Feld | Theoretical basis for PER diagrams is described in Stanley C. R., and Madeisky H. E., 1996 Lithogeochemical Exploration for Metasomatic Zones Associated with Hydrothermal Mineral Deposits Using Pearce Element Ratio Analysis | `KSConProCa` |
| Orthoclase Control (Nb) No Proj | Theoretical basis for PER diagrams is described in Stanley C. R., and Madeisky H. E., 1996 Lithogeochemical Exploration for Metasomatic Zones Associated with Hydrothermal Mineral Deposits Using Pearce Element Ratio Analysis | `OrtConNoPr` |
| PL Control (Nb) Proj from K Feld | Theoretical basis for PER diagrams is described in Stanley C. R., and Madeisky H. E., 1996 Lithogeochemical Exploration for Metasomatic Zones Associated with Hydrothermal Mineral Deposits Using Pearce Element Ratio Analysis | `PLConProKF` |
| Plag Feldspar Control (Nb) No Proj | Theoretical basis for PER diagrams is described in Stanley C. R., and Madeisky H. E., 1996 Lithogeochemical Exploration for Metasomatic Zones Associated with Hydrothermal Mineral Deposits Using Pearce Element Ratio Analysis | `PlaFelConN` |

### Molar Ratio / Element Ratio (PER) / Nb / Fractionation

| Diagram | Reference | Classification field |
|---|---|---|
| QZ vs FS Diagram (Nb) | Stanley C. R., and Madeisky H. E., 1996 Lithogeochemical Exploration for Metasomatic Zones Associated with Hydrothermal Mineral Deposits Using Pearce Element Ratio Analysis | `QZFS` |

### Molar Ratio / Element Ratio (PER) / Nb / Sulphide

| Diagram | Reference | Classification field |
|---|---|---|
| Sulphide Fe vs S (Nb) | Stanley C. R., and Madeisky H. E., 1996 Lithogeochemical Exploration for Metasomatic Zones Associated with Hydrothermal Mineral Deposits Using Pearce Element Ratio Analysis | `SulFeS` |

### Molar Ratio / Element Ratio (PER) / Ti / Basaltic Composition

| Diagram | Reference | Classification field |
|---|---|---|
| Basalt Control Diagram Ti (Ferrous & Ferric Fe) | Theoretical basis for PER diagrams is described in Stanley C. R., and Madeisky H. E., 1996 Lithogeochemical Exploration for Metasomatic Zones Associated with Hydrothermal Mineral Deposits Using Pearce Element Ratio Analysis | `BasConTi` |
| Basalt Control Diagram Ti (Total Fe) | Stanley C. R., and Madeisky H. E., 1996 Lithogeochemical Exploration for Metasomatic Zones Associated with Hydrothermal Mineral Deposits Using Pearce Element Ratio Analysis | `BasConTi2` |

### Molar Ratio / Element Ratio (PER) / Ti / Carbonate

| Diagram | Reference | Classification field |
|---|---|---|
| Carbonate Ca vs CO2 (Ti) | Stanley C. R., and Madeisky H. E., 1996 Lithogeochemical Exploration for Metasomatic Zones Associated with Hydrothermal Mineral Deposits Using Pearce Element Ratio Analysis | `CarCaCO22` |
| Carbonate Fe vs CO2 (Ti) | Stanley C. R., and Madeisky H. E., 1996 Lithogeochemical Exploration for Metasomatic Zones Associated with Hydrothermal Mineral Deposits Using Pearce Element Ratio Analysis | `CarFeCO22` |
| Carbonate Mg vs CO2 (Ti) | Stanley C. R., and Madeisky H. E., 1996 Lithogeochemical Exploration for Metasomatic Zones Associated with Hydrothermal Mineral Deposits Using Pearce Element Ratio Analysis | `CarMgCO22` |
| Carbonate Mn vs CO2 (Ti) | Stanley C. R., and Madeisky H. E., 1996 Lithogeochemical Exploration for Metasomatic Zones Associated with Hydrothermal Mineral Deposits Using Pearce Element Ratio Analysis | `CarMnCO22` |

### Molar Ratio / Element Ratio (PER) / Ti / Feldspar

| Diagram | Reference | Classification field |
|---|---|---|
| AB control (Ti) Proj from K & Ca Feld | Stanley C. R., and Madeisky H. E., 1996 Lithogeochemical Exploration for Metasomatic Zones Associated with Hydrothermal Mineral Deposits Using Pearce Element Ratio Analysis | `ABConProK2` |
| AB vs KF Diagram (Ti) | Stanley C. R., and Madeisky H. E., 1996 Lithogeochemical Exploration for Metasomatic Zones Associated with Hydrothermal Mineral Deposits Using Pearce Element Ratio Analysis | `ABKF2` |
| AF Control (Ti) Proj from Ca Feld | Stanley C. R., and Madeisky H. E., 1996 Lithogeochemical Exploration for Metasomatic Zones Associated with Hydrothermal Mineral Deposits Using Pearce Element Ratio Analysis | `AFConProC2` |
| Albite Control (Ti) Na vs Al No Proj | Stanley C. R., and Madeisky H. E., 1996 Lithogeochemical Exploration for Metasomatic Zones Associated with Hydrothermal Mineral Deposits Using Pearce Element Ratio Analysis | `AlbConNaA2` |
| Alkali Feldspar Control (Ti) No Proj | Stanley C. R., and Madeisky H. E., 1996 Lithogeochemical Exploration for Metasomatic Zones Associated with Hydrothermal Mineral Deposits Using Pearce Element Ratio Analysis | `AlkFelCon2` |
| AN Control (Ti) Proj from K & Na Feld | Theoretical basis for PER diagrams is described in Stanley C. R., and Madeisky H. E., 1996 Lithogeochemical Exploration for Metasomatic Zones Associated with Hydrothermal Mineral Deposits Using Pearce Element Ratio Analysis | `ANConProK2` |
| Anorthite Control (Ti) No Proj, Al-Ca Adjust | Stanley C. R., and Madeisky H. E., 1996 Lithogeochemical Exploration for Metasomatic Zones Associated with Hydrothermal Mineral Deposits Using Pearce Element Ratio Analysis | `AnoConNoP2` |
| Anorthite Control Diagram (Ti) | Stanley C. R., and Madeisky H. E., 1996 Lithogeochemical Exploration for Metasomatic Zones Associated with Hydrothermal Mineral Deposits Using Pearce Element Ratio Analysis | `AnoCon2` |
| Feldspar Control (Ti) Ca, Na K Feld No Proj | Theoretical basis for PER diagrams is described in Stanley C. R., and Madeisky H. E., 1996 Lithogeochemical Exploration for Metasomatic Zones Associated with Hydrothermal Mineral Deposits Using Pearce Element Ratio Analysis | `FelConCaN2` |
| FS Control (Ti) Ca, Na, K Feld, Al-Ca Adjust | Theoretical basis for PER diagrams is described in Stanley C. R., and Madeisky H. E., 1996 Lithogeochemical Exploration for Metasomatic Zones Associated with Hydrothermal Mineral Deposits Using Pearce Element Ratio Analysis | `FSConCaNa2` |
| KS Control (Ti) Proj from Ca & Na Feld | Theoretical basis for PER diagrams is described in Stanley C. R., and Madeisky H. E., 1996 Lithogeochemical Exploration for Metasomatic Zones Associated with Hydrothermal Mineral Deposits Using Pearce Element Ratio Analysis | `KSConProC2` |
| Orthoclase Control (Ti) No Proj | Theoretical basis for PER diagrams is described in Stanley C. R., and Madeisky H. E., 1996 Lithogeochemical Exploration for Metasomatic Zones Associated with Hydrothermal Mineral Deposits Using Pearce Element Ratio Analysis | `OrtConNoP2` |
| PL Control (Ti) Proj from K Feld | Theoretical basis for PER diagrams is described in Stanley C. R., and Madeisky H. E., 1996 Lithogeochemical Exploration for Metasomatic Zones Associated with Hydrothermal Mineral Deposits Using Pearce Element Ratio Analysis | `PLConProK2` |
| Plag Feldspar Control (Ti) No Proj | Theoretical basis for PER diagrams is described in Stanley C. R., and Madeisky H. E., 1996 Lithogeochemical Exploration for Metasomatic Zones Associated with Hydrothermal Mineral Deposits Using Pearce Element Ratio Analysis | `PlaFelCon2` |

### Molar Ratio / Element Ratio (PER) / Ti / Fractionation

| Diagram | Reference | Classification field |
|---|---|---|
| QZ vs FS Diagram (Ti) | Stanley C. R., and Madeisky H. E., 1996 Lithogeochemical Exploration for Metasomatic Zones Associated with Hydrothermal Mineral Deposits Using Pearce Element Ratio Analysis | `QZFS2` |

### Molar Ratio / Element Ratio (PER) / Ti / Sulphide

| Diagram | Reference | Classification field |
|---|---|---|
| Sulphide Fe vs S (Ti) | Stanley C. R., and Madeisky H. E., 1996 Lithogeochemical Exploration for Metasomatic Zones Associated with Hydrothermal Mineral Deposits Using Pearce Element Ratio Analysis | `SulFeS2` |

### Molar Ratio / Element Ratio (PER) / Zr / Basaltic Composition

| Diagram | Reference | Classification field |
|---|---|---|
| Basalt Control Diagram Zr (Ferrous & Ferric Fe) | Theoretical basis for PER diagrams is described in Stanley C. R., and Madeisky H. E., 1996 Lithogeochemical Exploration for Metasomatic Zones Associated with Hydrothermal Mineral Deposits Using Pearce Element Ratio Analysis | `BasConZr` |
| Basalt Control Diagram Zr (Total Fe) | Stanley C. R., and Madeisky H. E., 1996 Lithogeochemical Exploration for Metasomatic Zones Associated with Hydrothermal Mineral Deposits Using Pearce Element Ratio Analysis | `BasConZr2` |

### Molar Ratio / Element Ratio (PER) / Zr / Carbonate

| Diagram | Reference | Classification field |
|---|---|---|
| Carbonate Ca vs CO2 (Zr) | Stanley C. R., and Madeisky H. E., 1996 Lithogeochemical Exploration for Metasomatic Zones Associated with Hydrothermal Mineral Deposits Using Pearce Element Ratio Analysis | `CarCaCO23` |
| Carbonate Fe vs CO2 (Zr) | Stanley C. R., and Madeisky H. E., 1996 Lithogeochemical Exploration for Metasomatic Zones Associated with Hydrothermal Mineral Deposits Using Pearce Element Ratio Analysis | `CarFeCO23` |
| Carbonate Mg vs CO2 (Zr) | Stanley C. R., and Madeisky H. E., 1996 Lithogeochemical Exploration for Metasomatic Zones Associated with Hydrothermal Mineral Deposits Using Pearce Element Ratio Analysis | `CarMgCO23` |
| Carbonate Mn vs CO2 (Zr) | Stanley C. R., and Madeisky H. E., 1996 Lithogeochemical Exploration for Metasomatic Zones Associated with Hydrothermal Mineral Deposits Using Pearce Element Ratio Analysis | `CarMnCO23` |

### Molar Ratio / Element Ratio (PER) / Zr / Feldspar

| Diagram | Reference | Classification field |
|---|---|---|
| AB control (Zr) Proj from K & Ca Feld | Theoretical basis for PER diagrams is described in Stanley C. R., and Madeisky H. E., 1996 Lithogeochemical Exploration for Metasomatic Zones Associated with Hydrothermal Mineral Deposits Using Pearce Element Ratio Analysis | `ABConProK3` |
| AB vs KF Diagram (Zr) | Stanley C. R., and Madeisky H. E., 1996 Lithogeochemical Exploration for Metasomatic Zones Associated with Hydrothermal Mineral Deposits Using Pearce Element Ratio Analysis | `ABKF3` |
| AF Control (Zr) Proj from Ca Feld | Theoretical basis for PER diagrams is described in Stanley C. R., and Madeisky H. E., 1996 Lithogeochemical Exploration for Metasomatic Zones Associated with Hydrothermal Mineral Deposits Using Pearce Element Ratio Analysis | `AFConProC3` |
| Albite Control (Zr) Na vs Al No Proj | Theoretical basis for PER diagrams is described in Stanley C. R., and Madeisky H. E., 1996 Lithogeochemical Exploration for Metasomatic Zones Associated with Hydrothermal Mineral Deposits Using Pearce Element Ratio Analysis | `AlbConNaA3` |
| Alkali Feldspar Control (Zr) No Proj | Theoretical basis for PER diagrams is described in Stanley C. R., and Madeisky H. E., 1996 Lithogeochemical Exploration for Metasomatic Zones Associated with Hydrothermal Mineral Deposits Using Pearce Element Ratio Analysis | `AlkFelCon3` |
| AN Control (Zr) Proj from K & Na Feld | Theoretical basis for PER diagrams is described in Stanley C. R., and Madeisky H. E., 1996 Lithogeochemical Exploration for Metasomatic Zones Associated with Hydrothermal Mineral Deposits Using Pearce Element Ratio Analysis | `ANConProK3` |
| Anorthite Control (Zr) No Proj, Al-Ca Adjust | Stanley C. R., and Madeisky H. E., 1996 Lithogeochemical Exploration for Metasomatic Zones Associated with Hydrothermal Mineral Deposits Using Pearce Element Ratio Analysis | `AnoConNoP3` |
| Anorthite Control Diagram (Zr) | Stanley C. R., and Madeisky H. E., 1996 Lithogeochemical Exploration for Metasomatic Zones Associated with Hydrothermal Mineral Deposits Using Pearce Element Ratio Analysis | `AnoCon3` |
| Feldspar Control (Zr) Ca, Na K Feld No Proj | Theoretical basis for PER diagrams is described in Stanley C. R., and Madeisky H. E., 1996 Lithogeochemical Exploration for Metasomatic Zones Associated with Hydrothermal Mineral Deposits Using Pearce Element Ratio Analysis | `FelConCaN3` |
| FS Control (Zr) Ca, Na, K Feld, Al-Ca Adjust | Theoretical basis for PER diagrams is described in Stanley C. R., and Madeisky H. E., 1996 Lithogeochemical Exploration for Metasomatic Zones Associated with Hydrothermal Mineral Deposits Using Pearce Element Ratio Analysis | `FSConCaNa3` |
| KS Control (Zr) Proj from Ca & Na Feld | Theoretical basis for PER diagrams is described in Stanley C. R., and Madeisky H. E., 1996 Lithogeochemical Exploration for Metasomatic Zones Associated with Hydrothermal Mineral Deposits Using Pearce Element Ratio Analysis | `KSConProC3` |
| Orthoclase Control (Zr) No Proj | Theoretical basis for PER diagrams is described in Stanley C. R., and Madeisky H. E., 1996 Lithogeochemical Exploration for Metasomatic Zones Associated with Hydrothermal Mineral Deposits Using Pearce Element Ratio Analysis | `OrtConNoP3` |
| PL Control (Zr) Proj from K Feld | Theoretical basis for PER diagrams is described in Stanley C. R., and Madeisky H. E., 1996 Lithogeochemical Exploration for Metasomatic Zones Associated with Hydrothermal Mineral Deposits Using Pearce Element Ratio Analysis | `PLConProK3` |
| Plag Feldspar Control (Zr) No Proj | Theoretical basis for PER diagrams is described in Stanley C. R., and Madeisky H. E., 1996 Lithogeochemical Exploration for Metasomatic Zones Associated with Hydrothermal Mineral Deposits Using Pearce Element Ratio Analysis | `PlaFelCon3` |

### Molar Ratio / Element Ratio (PER) / Zr / Fractionation

| Diagram | Reference | Classification field |
|---|---|---|
| QZ vs FS Diagram (Zr) | Stanley C. R., and Madeisky H. E., 1996 Lithogeochemical Exploration for Metasomatic Zones Associated with Hydrothermal Mineral Deposits Using Pearce Element Ratio Analysis | `QZFS3` |

### Molar Ratio / Element Ratio (PER) / Zr / Sulphide

| Diagram | Reference | Classification field |
|---|---|---|
| Sulphide Fe vs S (Zr) | Stanley C. R., and Madeisky H. E., 1996 Lithogeochemical Exploration for Metasomatic Zones Associated with Hydrothermal Mineral Deposits Using Pearce Element Ratio Analysis | `SulFeS3` |

### Rock Classification / IUGS Diagrams

| Diagram | Reference | Classification field |
|---|---|---|
| Carbonatite Rock Classification | Le Maitre, R. W. (editor), Bateman, P., Dudek, A., Keller, J. et al. 1989 A Classification of Igneous rocks and Glossary of Terms: Recommendations of the International Union of Geological Sciences Subcommission on the Systematics of Igneous Rocks. Blackwell Scientific Publications, Oxford. | `CarRocCla` |
| Gabbroic Rock Classification Plag-Px-Hbl | Le Maitre, R. W. (editor), Bateman, P., Dudek, A., Keller, J. et al. 1989 A Classification of Igneous rocks and Glossary of Terms: Recommendations of the International Union of Geological Sciences Subcommission on the Systematics of Igneous Rocks. Blackwell Scientific Publications, Oxford. | `GabRocClaP` |
| Gabbroic Rock Classification Plag-Px-Ol | Le Maitre, R. W. (editor), Bateman, P., Dudek, A., Keller, J. et al. 1989 A Classification of Igneous rocks and Glossary of Terms: Recommendations of the International Union of Geological Sciences Subcommission on the Systematics of Igneous Rocks. Blackwell Scientific Publications, Oxford. | `GabRocCla2` |
| Melilitic Rock Classification (Plutonic) | Le Maitre, R. W. (editor), Bateman, P., Dudek, A., Keller, J. et al. 1989 A Classification of Igneous rocks and Glossary of Terms: Recommendations of the International Union of Geological Sciences Subcommission on the Systematics of Igneous Rocks. Blackwell Scientific Publications, Oxford. | `MelRocCla` |
| Melilitic Rock Classification (Volcanic) | Le Maitre, R. W. (editor), Bateman, P., Dudek, A., Keller, J. et al. 1989 A Classification of Igneous rocks and Glossary of Terms: Recommendations of the International Union of Geological Sciences Subcommission on the Systematics of Igneous Rocks. Blackwell Scientific Publications, Oxford. | `MelRocCla2` |
| Pyroclastic Rock Classification | Schmid, R., 1981. Descriptive nomenclature and classification of pyroclastic deposits and fragments: Recommendations of the International Union of Geological Sciences Subcommission on the Systematics of Igneous Rocks. Geology. The Geological Society of America. Boulder. Vol. 9, p. 41-43. | `PyrRocCla` |
| QAP Rock Classification (Plutonic) | Le Maitre, R. W. (editor), Bateman, P., Dudek, A., Keller, J. et al. 1989 A Classification of Igneous rocks and Glossary of Terms: Recommendations of the International Union of Geological Sciences Subcommission on the Systematics of Igneous Rocks. Blackwell Scientific Publications, Oxford. | `QAPRocCla` |
| QAP Rock Classification (Plutonic) Normative | Schmid, R., 1981. Descriptive nomenclature and classification of pyroclastic deposits and fragments: Recommendations of the International Union of Geological Sciences Subcommission on the Systematics of Igneous Rocks. Geology. The Geological Society of America. Boulder. Vol. 9, p. 41-43. | `QAPRocClaN` |
| QAP Rock Classification (Volcanic) | Le Maitre, R. W. (editor), Bateman, P., Dudek, A., Keller, J. et al. 1989 A Classification of Igneous rocks and Glossary of Terms: Recommendations of the International Union of Geological Sciences Subcommission on the Systematics of Igneous Rocks. Blackwell Scientific Publications, Oxford. | `QAPRocCla2` |
| QAP Rock Classification (Volcanic) Normative | Le Maitre, R. W. (editor), Bateman, P., Dudek, A., Keller, J. et al. 1989 A Classification of Igneous rocks and Glossary of Terms: Recommendations of the International Union of Geological Sciences Subcommission on the Systematics of Igneous Rocks. Blackwell Scientific Publications, Oxford. | `QAPRocCla3` |
| Ultramafic Rock Classification Ol-Opx-Cpx | Le Maitre, R. W. (editor), Bateman, P., Dudek, A., Keller, J. et al. 1989 A Classification of Igneous rocks and Glossary of Terms: Recommendations of the International Union of Geological Sciences Subcommission on the Systematics of Igneous Rocks. Blackwell Scientific Publications, Oxford. | `UltRocClaO` |
| Ultramafic Rock Classification Ol-Px-Hbl | Le Maitre, R. W. (editor), Bateman, P., Dudek, A., Keller, J. et al. 1989 A Classification of Igneous rocks and Glossary of Terms: Recommendations of the International Union of Geological Sciences Subcommission on the Systematics of Igneous Rocks. Blackwell Scientific Publications, Oxford. | `UltRocCla2` |

### Rock Classification / Major Elements

| Diagram | Reference | Classification field |
|---|---|---|
| AFM (Ferric & Ferrous Fe) | Curves after Irvine and Baragar (blue), 1971 and Kuno (red), 1968 | `AFM` |
| AFM (Total Fe) | Curves after Irvine and Baragar, 1971 and Kuno, 1968. Rollinson, 1993, Using Geochemical Data, p75-76 | `AFM2` |
| Alkalinity Index vs SiO2 (Frost & Frost, 2008) | Frost, B.R. and Frost, C.D., 2008, A geochemical classification for feldspathic igneous rocks. Journal of Petrology, v. 49, p. 1955-1969. | `AlkIndSio` |
| Alumina Saturation (Barton & Young, 2002) | Barton, M.D. and Young, S., 2002, Non-pegmatitic deposits of beryllium: mineralogy, geology, phase equilibria and origin in E.S. Grew, ed., Beryllium: Mineralogy, Petrology and Geochemistry: Reviews in Mineralogy and Geochemistry, v. 50, p. 591-691. | `AluSat` |
| Aluminum Saturation Index vs SiO2 (Frost & Frost, 2008) | Frost, B.R. and Frost, C.D., 2008, A geochemical classification for feldspathic igneous rocks. Journal of Petrology, v. 49, p. 1955-1969. | `AluSatIndS` |
| Andesite Types K2O vs SiO2 (Gill, 1980) | Gill J. B. 1981. Orogenic Andesites and Plate Tectonics | `AndTypK2OS` |
| Basaltic Andesites & Basalts of Oceanic Regions (Mullen, 1983) | Mullen, 1983 Mullen, E.D. 1983. MnO/TiO2/P2O5: a minor element discriminant for basaltic rocks of oceanic environments and its implications for petrogenesis. Earth and Planetary Science Letters, vol. 62, pp. 53-62. | `BasAndBasO` |
| Jensen Cation Plot (Ferric & Ferrous Fe) | Jensen 1976, from Rollinson, 1993, Using Geochemical Data, p 63 | `JenCat` |
| Jensen Cation Plot (Total Fe) | Jensen 1976, from Rollinson, 1993, Using Geochemical Data, p 63 | `JenCat2` |
| Jensen Cation Plot Kalgoorlie MUM (Halley, 2021) | Halley, 2021 after Smithies, RH and Lowrey, JR 2020, Eastern Goldfields greenstone geochemical barcoding project: notes to accompany 2020 data release: Geological Survey of Western Australia, Record 2020/6, 4p. | `JenCatKalM` |
| Kimberlite Si vs Fe Ratio  (Tappe et al, 2006) | Tappe, S., Foley, S. F., Jenner, G. A., Heaman, L. M.,Kjarsgaard, B. A., Romer, R. L., Stracke, A., Joyce, N. & Hoefs, J.(2006). Genesis of ultramafic lamprophyres and carbonatites at Aillik Bay, Labrador: a consequence of incipient lithospheric thinning beneath the North Atlantic Craton. Journal of Petrology 47(7), pp. 1261-1315 | `KimSiFeRat` |
| Kimberlite SiO2 vs Peralkalinity Index (Eccles et al, 2004) | Eccles, D.R., Luth, R.W., Heaman, L.M. and Creaser, R.A. (2004): Petrogenesis of the Late Cretaceous Northern Alberta Kimberlite Province, 8th International Kimberlite Conference, Volume Proceedings; Lithos, v. 76, pp. 435-461. | `KimSioPerI` |
| Plutonic Rock Classification (Debon and Le Fort, 1983) | Debon, F. & Le Fort, P. (1983). A chemical and mineralogical classification of common plutonic rocks and associations. Transactions of the Royal Society of Edinburgh, Earth Sciences 73, pp. 135-149 | `PluRocCla` |
| Plutonic Rock Classification (Enrique & Esteve, 2019) | Enrique, E. and Esteve, S., 2019, A chemical approximation to the modal QAPF and normative Q' (F')-ANOR classification of the igneous rocks based on their SiO2-CaO-K2O content. Sociedad Geologica Espana Geogaceta, 66. | `PluRocCla2` |
| Provenance Signatures (Mod after Roser & Korsch, 1988) | Roser, B.P. and Korsch, R.J. 1988 provenance signatures of sandstone-mudstone suites determined using discriminant function analysis of major-element data. Chem. Geol. 67: 119-139. | `ProSig` |
| Provenance Signatures (Roser & Korsch, 1988) | Roser, B.P. and Korsch, R.J. 1988 provenance signatures of sandstone-mudstone suites determined using discriminant function analysis of major-element data. Chem. Geol. 67: 119-139. | `ProSig2` |
| R1-R2 Plutonic  (De La Roche, 1980) | De la Roche et al, 1980. A classification of volcanic and plutonic rocks using R1 R2 diagram and major element analyses - Its relationships with current nomenclature. Chem. Geol., 29: 183-210 | `R1R2Plu` |
| R1-R2 Volcanic (De La Roche, 1980) | De la Roche et al, 1980. A classification of volcanic and plutonic rocks using R1 R2 diagram and major element analyses - Its relationships with current nomenclature. Chem. Geol., 29: 183-210 | `R1R2Vol` |
| Sandstones & Shales (Herron, 1988) | Herron, M. M., 1988 Geochemical classification of terrigenous sands and shales from core or log data. J. Sed. Petrol. 58, 820-829 | `SanSha` |
| Sedimentary Rocks SiO2-Al2O3+Fe2O3-CaO+MgO (Hasterok et al, 2018) | Hasterok, D., Gard, M., Webb, J., 2018. On the radiogenic heat production of metamorphic, igneous, and sedimentary rocks. Geoscience Frontiers 9, 1777-1794; after Mason, B., 1966. Principles of Geochemistry, 3rd ed. Wiley, New York. | `Hastrk2018` |
| TAS Plutonic (Middlemost, 1994) | Middlemost, E.A.K., 1994, Naming materials in the magma/igneous rock system; Earth-Science Reviews, v. 37, pp. 215-224 | `TASPlu` |
| TAS Plutonic (Wilson, 1989) | Wilson, M., 1989. Igneous Petrogenesis. Unwin Hyman, London; after Cox, K.G., Bell, J.D., Pankhurst, R.J., 1979. The Interpretation of Igneous Rocks. George Allen & Unwin, London. | `Wilsn89TAS` |
| TAS Volcanic (Cox et al, 1979) | Cox, K.G., Bell, J.D., Pankhurst, R.J., 1979. The Interpretation of Igneous Rocks. George Allen & Unwin, London. | `Cox79_TAS` |
| TAS Volcanic (Le Maitre et al, 1989) | Le Maitre, R. W. (1989). A Classification of Igneous Rocks and Glossary of Terms. Recommendations of the IUGS Commission on the Systematics of Igneous Rocks. Oxford: Blackwell. Derived from work found in Le Bas, M. J., Le Maitre, R. W., Streckeisen, A. & Zanettin, B. (1986). A chemical classification of volcanic rocks based on the total alkali–silica diagram. Journal of Petrology 27, 745–750. | `TASVol` |
| Volcanic Alkaline-Subalkaline Curve (Irvine & Baragar, 1971) | Curve after Irvine and Baragar, 1971. Using Geochemical Data, by Hugh Rollinson, 1993. Page 53 | `VolAlkSubC` |
| Volcanic K2O vs SiO2 Subalkalic Subdivisions (Various) | Peccerillo-Taylor, 1976, after Rollinson, 1993, Using Geochemical Data, p51-52, 56 | `VolK2OSioS` |
| Volcanic Rock Classification (Enrique & Esteve, 2019) | Enrique, E. and Esteve, S., 2019, A chemical approximation to the modal QAPF and normative Q' (F')-ANOR classification of the igneous rocks based on their SiO2-CaO-K2O content. Sociedad Geologica Espana Geogaceta, 66. | `VolRocCla` |

### Rock Classification / Niggli Diagrams

| Diagram | Reference | Classification field |
|---|---|---|
| Niggli (al+fm)-(c+alk) vs si Diagram (Common Minerals) | Fig 4. McDonald, I. (2024) Reimagining Niggli Numbers for modern data applications in petrology and exploration geochemistry. Chemical Geology, volume 650, article number 121915, DOI: 10.1016/j.chemgeo.2023.121915 Muthuswami, T.N., (1952) Niggli & principles of Igneous petrogenesis. In Proceedings of the Indian Academy of Sciences, Section A (Vol. 36, No. 1, pp. 1-40). Indian Academy of Sciences. Niggli, P. (1954) Rocks and Mineral Deposits, W.H. Freeman and Co, San Francisco, 559pp. Niggli, P., Winterhalter, R.U. and Quervain, F.D., (1930) Chemismus schweizerischer Gesteine. Beit. Geol. Schweiz, Geotech. Ser., v 14. | `NigSi` |
| Niggli (al+fm)-(c+alk) vs si Diagram (Mineral Nodes) | Fig 6a. McDonald, I. (2024) Reimagining Niggli Numbers for modern data applications in petrology and exploration geochemistry. Chemical Geology, volume 650, article number 121915, DOI: 10.1016/j.chemgeo.2023.121915 Muthuswami, T.N., (1952) Niggli's principles of Igneous petrogenesis. In Proceedings of the Indian Academy of Sciences, Section A (Vol. 36, No. 1, pp. 1-40). Indian Academy of Sciences. Niggli, P. (1954) Rocks and Mineral Deposits, W.H. Freeman and Co, San Francisco, 559pp. Niggli, P., Winterhalter, R.U. and Quervain, F.D., (1930) Chemismus schweizerischer Gesteine. Beit. Geol. Schweiz, Geotech. Ser., v 14. | `NigSi2` |
| Niggli (al-alk) vs (al+fm)-(c+alk) Diagram (Common Minerals) | Fig 7. McDonald, I. (2024) Reimagining Niggli Numbers for modern data applications in petrology and exploration geochemistry. Chemical Geology, volume 650, article number 121915, DOI: 10.1016/j.chemgeo.2023.121915 Muthuswami, T.N., (1952) Niggli's principles of Igneous petrogenesis. In Proceedings of the Indian Academy of Sciences, Section A (Vol. 36, No. 1, pp. 1-40). Indian Academy of Sciences. Niggli, P. (1954) Rocks and Mineral Deposits, W.H. Freeman and Co, San Francisco, 559pp. Niggli, P., Winterhalter, R.U. and Quervain, F.D., (1930) Chemismus schweizerischer Gesteine. Beit. Geol. Schweiz, Geotech. Ser., v 14. | `Nig` |
| Niggli (al-alk) vs (al+fm)-(c+alk) Diagram (OPX and OL) | Fig 8a. McDonald, I. (2024) Reimagining Niggli Numbers for modern data applications in petrology and exploration geochemistry. Chemical Geology, volume 650, article number 121915, DOI: 10.1016/j.chemgeo.2023.121915 Muthuswami, T.N., (1952) Niggli's principles of Igneous petrogenesis. In Proceedings of the Indian Academy of Sciences, Section A (Vol. 36, No. 1, pp. 1-40). Indian Academy of Sciences. Niggli, P. (1954) Rocks and Mineral Deposits, W.H. Freeman and Co, San Francisco, 559pp. Niggli, P., Winterhalter, R.U. and Quervain, F.D., (1930) Chemismus schweizerischer Gesteine. Beit. Geol. Schweiz, Geotech. Ser., v 14. | `Nig2` |
| Niggli (al-alk) vs c Diagram (Carb Calc Silicate Skarn Minerals) | Fig 3b. McDonald, I. (2024) Reimagining Niggli Numbers for modern data applications in petrology and exploration geochemistry. Chemical Geology, volume 650, article number 121915, DOI: 10.1016/j.chemgeo.2023.121915 Muthuswami, T.N., (1952) Niggli's principles of Igneous petrogenesis. In Proceedings of the Indian Academy of Sciences, Section A (Vol. 36, No. 1, pp. 1-40). Indian Academy of Sciences. Niggli, P. (1954) Rocks and Mineral Deposits, W.H. Freeman and Co, San Francisco, 559pp. Niggli, P., Winterhalter, R.U. and Quervain, F.D., (1930) Chemismus schweizerischer Gesteine. Beit. Geol. Schweiz, Geotech. Ser., v 14. | `NigC` |
| Niggli (al-alk) vs c Diagram (Carbonate-Bearing Sed Rocks) | Fig 3a. McDonald, I. (2024) Reimagining Niggli Numbers for modern data applications in petrology and exploration geochemistry. Chemical Geology, volume 650, article number 121915, DOI: 10.1016/j.chemgeo.2023.121915 Muthuswami, T.N., (1952) Niggli's principles of Igneous petrogenesis. In Proceedings of the Indian Academy of Sciences, Section A (Vol. 36, No. 1, pp. 1-40). Indian Academy of Sciences. Niggli, P. (1954) Rocks and Mineral Deposits, W.H. Freeman and Co, San Francisco, 559pp. Niggli, P., Winterhalter, R.U. and Quervain, F.D., (1930) Chemismus schweizerischer Gesteine. Beit. Geol. Schweiz, Geotech. Ser., v 14. | `NigC2` |
| Niggli (al-alk) vs c Diagram (Common Minerals) | Fig 1. McDonald, I. (2024) Reimagining Niggli Numbers for modern data applications in petrology and exploration geochemistry. Chemical Geology, volume 650, article number 121915, DOI: 10.1016/j.chemgeo.2023.121915 Muthuswami, T.N., (1952) Niggli's principles of Igneous petrogenesis. In Proceedings of the Indian Academy of Sciences, Section A (Vol. 36, No. 1, pp. 1-40). Indian Academy of Sciences. Niggli, P. (1954) Rocks and Mineral Deposits, W.H. Freeman and Co, San Francisco, 559pp. Niggli, P., Winterhalter, R.U. and Quervain, F.D., (1930) Chemismus schweizerischer Gesteine. Beit. Geol. Schweiz, Geotech. Ser., v 14. | `NigC3` |
| Niggli (al-alk) vs k Diagram (Alteration Minerals) | Fig 9a. McDonald, I. (2024) Reimagining Niggli Numbers for modern data applications in petrology and exploration geochemistry. Chemical Geology, volume 650, article number 121915, DOI: 10.1016/j.chemgeo.2023.121915 Muthuswami, T.N., (1952) Niggli's principles of Igneous petrogenesis. In Proceedings of the Indian Academy of Sciences, Section A (Vol. 36, No. 1, pp. 1-40). Indian Academy of Sciences. Niggli, P. (1954) Rocks and Mineral Deposits, W.H. Freeman and Co, San Francisco, 559pp. Niggli, P., Winterhalter, R.U. and Quervain, F.D., (1930) Chemismus schweizerischer Gesteine. Beit. Geol. Schweiz, Geotech. Ser., v 14. | `NigK` |
| Niggli (al-alk)-k-c (Minerals and Rocks) | Fig 4. McDonald, I. (2024) Reimagining Niggli Numbers for modern data applications in petrology and exploration geochemistry. Chemical Geology, volume 650, article number 121915, DOI: 10.1016/j.chemgeo.2023.121915 Muthuswami, T.N., (1952) Niggli's principles of Igneous petrogenesis. In Proceedings of the Indian Academy of Sciences, Section A (Vol. 36, No. 1, pp. 1-40). Indian Academy of Sciences. Niggli, P. (1954) Rocks and Mineral Deposits, W.H. Freeman and Co, San Francisco, 559pp. Niggli, P., Winterhalter, R.U. and Quervain, F.D., (1930) Chemismus schweizerischer Gesteine. Beit. Geol. Schweiz, Geotech. Ser., v 14. | `NigKC` |
| Niggli c vs mg Diagram (Common Minerals) | Fig 10a. McDonald, I. (2024) Reimagining Niggli Numbers for modern data applications in petrology and exploration geochemistry. Chemical Geology, volume 650, article number 121915, DOI: 10.1016/j.chemgeo.2023.121915 Muthuswami, T.N., (1952) Niggli's principles of Igneous petrogenesis. In Proceedings of the Indian Academy of Sciences, Section A (Vol. 36, No. 1, pp. 1-40). Indian Academy of Sciences. Niggli, P. (1954) Rocks and Mineral Deposits, W.H. Freeman and Co, San Francisco, 559pp. Niggli, P., Winterhalter, R.U. and Quervain, F.D., (1930) Chemismus schweizerischer Gesteine. Beit. Geol. Schweiz, Geotech. Ser., v 14. | `NigCMg` |
| Niggli mg-c-al-alk (Minerals and Rocks) | Fig 4. McDonald, I. (2024) Reimagining Niggli Numbers for modern data applications in petrology and exploration geochemistry. Chemical Geology, volume 650, article number 121915, DOI: 10.1016/j.chemgeo.2023.121915 Leake, B. E. (1964). The chemical distinction between ortho- and para-amphibolites. Journal of Petrology, 5(2), 238–254. https://doi.org/10.1093/petrology/5.2.238 Muthuswami, T.N., (1952) Niggli's principles of Igneous petrogenesis. In Proceedings of the Indian Academy of Sciences, Section A (Vol. 36, No. 1, pp. 1-40). Indian Academy of Sciences. Niggli, P. (1954) Rocks and Mineral Deposits, W.H. Freeman and Co, San Francisco, 559pp. Niggli, P., Winterhalter, R.U. and Quervain, F.D., (1930) Chemismus schweizerischer Gesteine. Beit. Geol. Schweiz, Geotech. Ser., v 14. | `NigMgCAlAl` |
| Niggli si vs mg Diagram (Common Mafic Minerals) | Fig 11a. McDonald, I. (2024) Reimagining Niggli Numbers for modern data applications in petrology and exploration geochemistry. Chemical Geology, volume 650, article number 121915, DOI: 10.1016/j.chemgeo.2023.121915 Muthuswami, T.N., (1952) Niggli's principles of Igneous petrogenesis. In Proceedings of the Indian Academy of Sciences, Section A (Vol. 36, No. 1, pp. 1-40). Indian Academy of Sciences. Niggli, P. (1954) Rocks and Mineral Deposits, W.H. Freeman and Co, San Francisco, 559pp. Niggli, P., Winterhalter, R.U. and Quervain, F.D., (1930) Chemismus schweizerischer Gesteine. Beit. Geol. Schweiz, Geotech. Ser., v 14. | `NigSiMg` |
| Niggli si-k-alk (Minerals and Rocks) | Fig 4. McDonald, I. (2024) Reimagining Niggli Numbers for modern data applications in petrology and exploration geochemistry. Chemical Geology, volume 650, article number 121915, DOI: 10.1016/j.chemgeo.2023.121915 Muthuswami, T.N., (1952) Niggli's principles of Igneous petrogenesis. In Proceedings of the Indian Academy of Sciences, Section A (Vol. 36, No. 1, pp. 1-40). Indian Academy of Sciences. Niggli, P. (1954) Rocks and Mineral Deposits, W.H. Freeman and Co, San Francisco, 559pp. Niggli, P., Winterhalter, R.U. and Quervain, F.D., (1930) Chemismus schweizerischer Gesteine. Beit. Geol. Schweiz, Geotech. Ser., v 14. | `NigSiKAlk` |

### Rock Classification / Niggli Diagrams / Total Fe

| Diagram | Reference | Classification field |
|---|---|---|
| Niggli (al+fm)-(c+alk) vs si Diagram (Common Minerals) - Total Fe | Fig 4. McDonald, I. (2024) Reimagining Niggli Numbers for modern data applications in petrology and exploration geochemistry. Chemical Geology, volume 650, article number 121915, DOI: 10.1016/j.chemgeo.2023.121915 Muthuswami, T.N., (1952) Niggli & principles of Igneous petrogenesis. In Proceedings of the Indian Academy of Sciences, Section A (Vol. 36, No. 1, pp. 1-40). Indian Academy of Sciences. Niggli, P. (1954) Rocks and Mineral Deposits, W.H. Freeman and Co, San Francisco, 559pp. Niggli, P., Winterhalter, R.U. and Quervain, F.D., (1930) Chemismus schweizerischer Gesteine. Beit. Geol. Schweiz, Geotech. Ser., v 14. | `NigSiTotFe` |
| Niggli (al+fm)-(c+alk) vs si Diagram (Mineral Nodes) - Total Fe | Fig 6a. McDonald, I. (2024) Reimagining Niggli Numbers for modern data applications in petrology and exploration geochemistry. Chemical Geology, volume 650, article number 121915, DOI: 10.1016/j.chemgeo.2023.121915 Muthuswami, T.N., (1952) Niggli's principles of Igneous petrogenesis. In Proceedings of the Indian Academy of Sciences, Section A (Vol. 36, No. 1, pp. 1-40). Indian Academy of Sciences. Niggli, P. (1954) Rocks and Mineral Deposits, W.H. Freeman and Co, San Francisco, 559pp. Niggli, P., Winterhalter, R.U. and Quervain, F.D., (1930) Chemismus schweizerischer Gesteine. Beit. Geol. Schweiz, Geotech. Ser., v 14. | `NigSiTotF2` |
| Niggli (al-alk) vs (al+fm)-(c+alk) Diagram (Common Minerals) - Total Fe | Fig 7. McDonald, I. (2024) Reimagining Niggli Numbers for modern data applications in petrology and exploration geochemistry. Chemical Geology, volume 650, article number 121915, DOI: 10.1016/j.chemgeo.2023.121915 Muthuswami, T.N., (1952) Niggli's principles of Igneous petrogenesis. In Proceedings of the Indian Academy of Sciences, Section A (Vol. 36, No. 1, pp. 1-40). Indian Academy of Sciences. Niggli, P. (1954) Rocks and Mineral Deposits, W.H. Freeman and Co, San Francisco, 559pp. Niggli, P., Winterhalter, R.U. and Quervain, F.D., (1930) Chemismus schweizerischer Gesteine. Beit. Geol. Schweiz, Geotech. Ser., v 14. | `NigTotFe` |
| Niggli (al-alk) vs (al+fm)-(c+alk) Diagram (OPX and OL) - Total Fe | Fig 8a. McDonald, I. (2024) Reimagining Niggli Numbers for modern data applications in petrology and exploration geochemistry. Chemical Geology, volume 650, article number 121915, DOI: 10.1016/j.chemgeo.2023.121915 Muthuswami, T.N., (1952) Niggli's principles of Igneous petrogenesis. In Proceedings of the Indian Academy of Sciences, Section A (Vol. 36, No. 1, pp. 1-40). Indian Academy of Sciences. Niggli, P. (1954) Rocks and Mineral Deposits, W.H. Freeman and Co, San Francisco, 559pp. Niggli, P., Winterhalter, R.U. and Quervain, F.D., (1930) Chemismus schweizerischer Gesteine. Beit. Geol. Schweiz, Geotech. Ser., v 14. | `NigTotFe2` |
| Niggli (al-alk) vs c Diagram (Carb Calc Silicate Skarn Minerals) - Total Fe | Fig 3b. McDonald, I. (2024) Reimagining Niggli Numbers for modern data applications in petrology and exploration geochemistry. Chemical Geology, volume 650, article number 121915, DOI: 10.1016/j.chemgeo.2023.121915 Muthuswami, T.N., (1952) Niggli's principles of Igneous petrogenesis. In Proceedings of the Indian Academy of Sciences, Section A (Vol. 36, No. 1, pp. 1-40). Indian Academy of Sciences. Niggli, P. (1954) Rocks and Mineral Deposits, W.H. Freeman and Co, San Francisco, 559pp. Niggli, P., Winterhalter, R.U. and Quervain, F.D., (1930) Chemismus schweizerischer Gesteine. Beit. Geol. Schweiz, Geotech. Ser., v 14. | `NigCTotFe` |
| Niggli (al-alk) vs c Diagram (Carbonate-Bearing Sed Rocks) - Total Fe | Fig 3a. McDonald, I. (2024) Reimagining Niggli Numbers for modern data applications in petrology and exploration geochemistry. Chemical Geology, volume 650, article number 121915, DOI: 10.1016/j.chemgeo.2023.121915 Muthuswami, T.N., (1952) Niggli's principles of Igneous petrogenesis. In Proceedings of the Indian Academy of Sciences, Section A (Vol. 36, No. 1, pp. 1-40). Indian Academy of Sciences. Niggli, P. (1954) Rocks and Mineral Deposits, W.H. Freeman and Co, San Francisco, 559pp. Niggli, P., Winterhalter, R.U. and Quervain, F.D., (1930) Chemismus schweizerischer Gesteine. Beit. Geol. Schweiz, Geotech. Ser., v 14. | `NigCTotFe2` |
| Niggli (al-alk) vs c Diagram (Common Minerals) - Total Fe | Fig 1. McDonald, I. (2024) Reimagining Niggli Numbers for modern data applications in petrology and exploration geochemistry. Chemical Geology, volume 650, article number 121915, DOI: 10.1016/j.chemgeo.2023.121915 Muthuswami, T.N., (1952) Niggli's principles of Igneous petrogenesis. In Proceedings of the Indian Academy of Sciences, Section A (Vol. 36, No. 1, pp. 1-40). Indian Academy of Sciences. Niggli, P. (1954) Rocks and Mineral Deposits, W.H. Freeman and Co, San Francisco, 559pp. Niggli, P., Winterhalter, R.U. and Quervain, F.D., (1930) Chemismus schweizerischer Gesteine. Beit. Geol. Schweiz, Geotech. Ser., v 14. | `NigCTotFe3` |
| Niggli (al-alk) vs k Diagram (Alteration Minerals) - Total Fe | Fig 9a. McDonald, I. (2024) Reimagining Niggli Numbers for modern data applications in petrology and exploration geochemistry. Chemical Geology, volume 650, article number 121915, DOI: 10.1016/j.chemgeo.2023.121915 Muthuswami, T.N., (1952) Niggli's principles of Igneous petrogenesis. In Proceedings of the Indian Academy of Sciences, Section A (Vol. 36, No. 1, pp. 1-40). Indian Academy of Sciences. Niggli, P. (1954) Rocks and Mineral Deposits, W.H. Freeman and Co, San Francisco, 559pp. Niggli, P., Winterhalter, R.U. and Quervain, F.D., (1930) Chemismus schweizerischer Gesteine. Beit. Geol. Schweiz, Geotech. Ser., v 14. | `NigKTotFe` |
| Niggli (al-alk)-k-c (Minerals and Rocks) Total Fe | Fig 4. McDonald, I. (2024) Reimagining Niggli Numbers for modern data applications in petrology and exploration geochemistry. Chemical Geology, volume 650, article number 121915, DOI: 10.1016/j.chemgeo.2023.121915 Muthuswami, T.N., (1952) Niggli's principles of Igneous petrogenesis. In Proceedings of the Indian Academy of Sciences, Section A (Vol. 36, No. 1, pp. 1-40). Indian Academy of Sciences. Niggli, P. (1954) Rocks and Mineral Deposits, W.H. Freeman and Co, San Francisco, 559pp. Niggli, P., Winterhalter, R.U. and Quervain, F.D., (1930) Chemismus schweizerischer Gesteine. Beit. Geol. Schweiz, Geotech. Ser., v 14. | `NigKCTotFe` |
| Niggli c vs mg Diagram (Common Minerals) - Total Fe | Fig 10a. McDonald, I. (2024) Reimagining Niggli Numbers for modern data applications in petrology and exploration geochemistry. Chemical Geology, volume 650, article number 121915, DOI: 10.1016/j.chemgeo.2023.121915 Muthuswami, T.N., (1952) Niggli's principles of Igneous petrogenesis. In Proceedings of the Indian Academy of Sciences, Section A (Vol. 36, No. 1, pp. 1-40). Indian Academy of Sciences. Niggli, P. (1954) Rocks and Mineral Deposits, W.H. Freeman and Co, San Francisco, 559pp. Niggli, P., Winterhalter, R.U. and Quervain, F.D., (1930) Chemismus schweizerischer Gesteine. Beit. Geol. Schweiz, Geotech. Ser., v 14. | `NigCMgTotF` |
| Niggli mg-c-al-alk (Minerals and Rocks) Total Fe | Fig 4. McDonald, I. (2024) Reimagining Niggli Numbers for modern data applications in petrology and exploration geochemistry. Chemical Geology, volume 650, article number 121915, DOI: 10.1016/j.chemgeo.2023.121915 Leake, B. E. (1964). The chemical distinction between ortho- and para-amphibolites. Journal of Petrology, 5(2), 238–254. https://doi.org/10.1093/petrology/5.2.238 Muthuswami, T.N., (1952) Niggli's principles of Igneous petrogenesis. In Proceedings of the Indian Academy of Sciences, Section A (Vol. 36, No. 1, pp. 1-40). Indian Academy of Sciences. Niggli, P. (1954) Rocks and Mineral Deposits, W.H. Freeman and Co, San Francisco, 559pp. Niggli, P., Winterhalter, R.U. and Quervain, F.D., (1930) Chemismus schweizerischer Gesteine. Beit. Geol. Schweiz, Geotech. Ser., v 14. | `NigMgCAlA2` |
| Niggli si vs mg Diagram (Common Mafic Minerals) - Total Fe | Fig 11a. McDonald, I. (2024) Reimagining Niggli Numbers for modern data applications in petrology and exploration geochemistry. Chemical Geology, volume 650, article number 121915, DOI: 10.1016/j.chemgeo.2023.121915 Muthuswami, T.N., (1952) Niggli's principles of Igneous petrogenesis. In Proceedings of the Indian Academy of Sciences, Section A (Vol. 36, No. 1, pp. 1-40). Indian Academy of Sciences. Niggli, P. (1954) Rocks and Mineral Deposits, W.H. Freeman and Co, San Francisco, 559pp. Niggli, P., Winterhalter, R.U. and Quervain, F.D., (1930) Chemismus schweizerischer Gesteine. Beit. Geol. Schweiz, Geotech. Ser., v 14. | `NigSiMgTot` |
| Niggli si-k-alk (Minerals and Rocks) Total Fe | Fig 4. McDonald, I. (2024) Reimagining Niggli Numbers for modern data applications in petrology and exploration geochemistry. Chemical Geology, volume 650, article number 121915, DOI: 10.1016/j.chemgeo.2023.121915 Muthuswami, T.N., (1952) Niggli's principles of Igneous petrogenesis. In Proceedings of the Indian Academy of Sciences, Section A (Vol. 36, No. 1, pp. 1-40). Indian Academy of Sciences. Niggli, P. (1954) Rocks and Mineral Deposits, W.H. Freeman and Co, San Francisco, 559pp. Niggli, P., Winterhalter, R.U. and Quervain, F.D., (1930) Chemismus schweizerischer Gesteine. Beit. Geol. Schweiz, Geotech. Ser., v 14. | `NigSiKAlkT` |

### Rock Classification / Regolith / Classification

| Diagram | Reference | Classification field |
|---|---|---|
| Regolith Fractionation (McQueen, 2006) | McQueen K.G., 2006. Unravelling the regolith with geochemistry. In Fitzpatrick R.W. and Shand P. (Eds) Regolith 2006-Consolidation and Dispersion of Ideas, CRC LEME, Perth Western Australia, pp230-235 | `RegFra` |
| Ti vs Zr (Hallberg, 1984) | Hallberg, J. A., 1984, A geochemical aid to igneous rock type identification in deeply weathered terrain. Journal of Geochemical Exploration, 20: 1-8 | `TiZr` |
| Zr-Al2O3-TiO2 (Garcia et al, 1994) | Garcia et al, 1994. Sedimentary Fractionations between Al, Ti, and Zr and the genesis of strongly peraluminous granites, The Journal of Geology, 1994, v. 102, p 411-422 Fig 9. | `ZrAl2Tio` |

### Rock Classification / Regolith / Weathering Trends / Nesbitt & Young

| Diagram | Reference | Classification field |
|---|---|---|
| A-CN-K | Nesbitt, HW, Young, GM: Prediction of some weathering trends of plutonic and volcanic rocks based on thermodynamic and kinetic considerations. Geochim Cosmochim Acta, 1984, 48: 1523-1534 Nesbitt, HW, Young, GM: Formation and diagenesis of weathering profiles. J Geol 1989. 97: 129-147 | `ACNK` |
| A-CN-K no Na | Nesbitt, HW, Young, GM: Prediction of some weathering trends of plutonic and volcanic rocks based on thermodynamic and kinetic considerations. Geochim Cosmochim Acta, 1984, 48: 1523-1534 Nesbitt, HW, Young, GM: Formation and diagenesis of weathering profiles. J Geol 1989. 97: 129-147 | `ACNKNoNa` |
| A-CNK-FM (Ferric & Ferrous Fe) | Nesbitt, HW, Young, GM: Prediction of some weathering trends of plutonic and volcanic rocks based on thermodynamic and kinetic considerations. Geochim Cosmochim Acta, 1984, 48: 1523-1534 Nesbitt, HW, Young, GM: Formation and diagenesis of weathering profiles. J Geol 1989. 97: 129-147 | `ACNKFM` |
| A-CNK-FM (Total Fe) | Nesbitt, HW, Young, GM: Prediction of some weathering trends of plutonic and volcanic rocks based on thermodynamic and kinetic considerations. Geochim Cosmochim Acta, 1984, 48: 1523-1534 Nesbitt, HW, Young, GM: Formation and diagenesis of weathering profiles. J Geol 1989. 97: 129-147 | `ACNKFM2` |
| A-CNK-FM (Total Fe) no Na | Nesbitt, HW, Young, GM: Prediction of some weathering trends of plutonic and volcanic rocks based on thermodynamic and kinetic considerations. Geochim Cosmochim Acta, 1984, 48: 1523-1534 Nesbitt, HW, Young, GM: Formation and diagenesis of weathering profiles. J Geol 1989. 97: 129-147 | `ACNKFMNoNa` |

### Rock Classification / Trace Elements

| Diagram | Reference | Classification field |
|---|---|---|
| Basalt Th-Hf-Ta (Wood, 1980) | From Wood (1980), found in Using Geochemical Data, by Hugh Rollinson, 1993. Page 182-185 | `BasThHfTa` |
| Basalt Th-Yb vs Nb-Yb (Pearce, 2008) | Pearce, J.A. 2008. Geochemical fingerprinting of oceanic basalts with applications to ophiolite classification and the search for Archean oceanic crust, Lithos. vol. 100, pp. 14-48 | `BasThYbNbY` |
| Basalt Th-Yb vs Nb-Yb (Pearce, 2014) | Pearce, J.A. 2008. Geochemical fingerprinting of oceanic basalts with applications to ophiolite classification and the search for Archean oceanic crust, Lithos. vol. 100, pp. 14-48 | `BasThYbNb2` |
| Basalt Th-Zr-Nb (Wood, 1980) | From Wood (1980), found in Using Geochemical Data, by Hugh Rollinson, 1993. Page 182-185. | `BasThZrNb` |
| Basalt Ti vs Th Kalgoorlie (Halley, 2021) | Halley, 2021 after Smithies, RH and Lowrey, JR 2020, Eastern Goldfields greenstone geochemical barcoding project: notes to accompany 2020 data release: Geological Survey of Western Australia, Record 2020/6, 4p. | `BasTiThKal` |
| Basalt Ti vs V (Shervais, 1982) | Shervais, 1982 in Rollinson, Using Geochemical Data, 1993 p.186 | `BasTiV` |
| Basalt Ti vs Zr (Pearce & Cann, 1973) | Pearce, J.A., Cann, J.R., 1973. Tectonic setting of basic volcanic rocks determined using trace element analyses. Earth and Planetary Science Letters 19, 290-300. | `PC1973ZrTi` |
| Basalt Ti-Zr-Sr (Pearce & Cann, 1973) | Pearce and Cann, 1973 in Rollinson, Using Geochemical Data, 1993 p.178 | `BasTiZrSr` |
| Basalt Ti-Zr-Y (Pearce & Cann, 1973) | Pearce and Cann, 1973 in Rollinson, Using Geochemical Data, 1993 p.175 | `BasTiZrY` |
| Basalt TiO2-Yb vs Nb-Yb (Pearce, 2008) | Pearce, J.A. 2008. Geochemical fingerprinting of oceanic basalts with applications to ophiolite classification and the search for Archean oceanic crust, Lithos. vol. 100, pp. 14-48 | `BasTioYbNb` |
| Basalt Zr-Nb-Y (Meschede, 1986) | Meschede, M., 1986. A method of discriminating between different types of mid-ocean ridge basalts and continental tholeiites with the Nb-Zr-Y diagram. Chemical Geology 56, 207-218. | `Mesch1986` |
| Granite Hf-Rb-Ta (after Harris et al, 1986) | after Harris et al 1986. Rollinson, H. Using Geochemical Data 1993. p205, Figure 5.27 (b). | `GraHfRbTa` |
| Granite Nb vs Y (Pearce et al, 1984) | Pearce, J.A., Harris, N.B.W., Tindle, A.G., 1984. Trace element discrimination diagrams for the tectonic interpretation of granitic rocks. Journal of Petrology 25, 956-983. | `Pearce84_Y` |
| Granite Ta vs Yb (Pearce et al, 1984) | Pearce et al., 1984 in Rollinson, Using Geochemical Data, 1993 p.203 | `GraTaYb` |
| Granite Y+Nb vs Rb (Pearce et al, 1984) | Pearce, J.A., Harris, N.B.W., Tindle, A.G., 1984. Trace element discrimination diagrams for the tectonic interpretation of granitic rocks. Journal of Petrology 25, 956-983. | `Pearce84Rb` |
| Granite Yb+Ta vs Rb (Pearce et al, 1984) | Pearce et al., 1984, in Rollinson, Using Geochemical Data, 1993, p.203 | `GraYbTaRb` |
| Komatiite Sc vs Cr Kalgoorlie (Halley, 2021) | Halley, 2021 after Smithies, RH and Lowrey, JR 2020, Eastern Goldfields greenstone geochemical barcoding project: notes to accompany 2020 data release: Geological Survey of Western Australia, Record 2020/6, 4p. | `KomScCrKal` |
| Magmatic Affinity Diagram (Ross and Bedard 2009) | Ross and Bedard, 2009. Magmatic affinity of modern and ancient subalkaline volcanic rocks determined from trace-element discrimination diagrams. Canadian Journal of Earth Sciences, vol. 46, pp. 823-839. | `MagAff` |
| Magmatic and Aqueous System Zr-Hf vs Y-Ho (Bau, 1996) | Bau, M. 1996. Controls on the fractionation of isovalent trace elements in magmatic and aqueous systems: evidence from Y/Ho, Zr/Hf, and lanthanide tetrad effect. Contrib Mineral Petrol, vol. 123, pp. 323-333 | `MagAquSysZ` |
| Pegmatite La-Ta vs Mg-Li Kamativi (Shaw et al, 2022) | Shaw, et al. 2022. The Magmatic-Hydrothermal Transition in Lithium Pegmatites: Petrographic and Geochemical Characteristics of Pegmatites from the Kamativi Area, Zimbabwe. The Canadian Mineralogist, vol. 60, pp. 1-31. | `PegLaTaMgL` |
| Tectonic Classification of Mafic Igneous Rocks (Cabanis & Lecolle, 1989) | Cabanis, B. and Lecolle, M., 1989, The La/10-Y/15-Nb/8 diagram: A tool for distinguishing volcanic series and discovering crustal mixing and/or contamination: Comptes Rendus de l'Academie des Sciences, Serie 2, Sciences de la Terre, 309, 20p. | `TecClaMafI` |
| Th-Co Discrimination Diagram (Hastie et al, 2007) | Hastie, A.R., Kerr, A.C., Pearce, J.A., Mitchell, S.F., 2007, Classification of Altered Volcanic Island Arc Rocks using Immobile Trace Elements: Development of the Th-Co Discrimination Diagram. Journal of Petrology, v. 48, p. 2341-2357 | `ThCoDis` |
| Volcanic Rocks (Winchester & Floyd, 1977) | Winchester, J.A., Floyd, P.A., 1977. Geochemical discrimination of different magma series and their differentiation products using immobile elements. Chemical Geology 20, 325-343. | `WF1977_NbY` |
| Volcanic Rocks Classification (Stanley, 2017) | Stanley, C.R. 2017. Molar Element Ratio Analysis of Lithogeochemical Data: A Toolbox for Use in Mineral Exploration and Mining, Exploration 17: Integrating the Geosciences: the Challenge of Discovery. Decennial Mineral Exploration Conference. Toronto, Oct. Paper 33, pp. 471-494 | `VolRocCla2` |
| Volcanic Rocks Modified (Pearce, 1996) | Pearce, J.A., 1996. A user's guide to basalt discrimination diagrams. In: Wyman, D.A. (Ed.), Trace Element Geochemistry of Volcanic Rocks: Applications for Massive Sulphide Exploration. Geological Association of Canada, Short Course Notes 12, 79-113. | `Pearce96Nb` |

### Rock Classification / Trace Elements / Granite A & I-S-M-type Differentiation (Whalen et al, 1987)

| Diagram | Reference | Classification field |
|---|---|---|
| Ga-Al vs  Agpaitic Index (Na+K)-Al molar | Whalen, J.B., Currie, K.L., and Chappell, B.W., 1987, A-type granites: geochemical characteristics, discrimination and petrogenesis. Contributions to Mineralogy and Petrology, v. 95, p. 407-419. | `GaAlAgpInd` |
| Ga-Al vs  K2O+Na2O | Whalen, J.B., Currie, K.L., and Chappell, B.W., 1987, A-type granites: geochemical characteristics, discrimination and petrogenesis. Contributions to Mineralogy and Petrology, v. 95, p. 407-419. | `GaAlK2ONa2` |
| Ga-Al vs (Fe Total)-MgO | Whalen, J.B., Currie, K.L., and Chappell, B.W., 1987, A-type granites: geochemical characteristics, discrimination and petrogenesis. Contributions to Mineralogy and Petrology, v. 95, p. 407-419. | `GaAlMgo` |
| Ga-Al vs (K2O)-MgO | Whalen, J.B., Currie, K.L., and Chappell, B.W., 1987, A-type granites: geochemical characteristics, discrimination and petrogenesis. Contributions to Mineralogy and Petrology, v. 95, p. 407-419. | `GaAlMgo2` |
| Ga-Al vs (Na2O+K2O)-CaO | Whalen, J.B., Currie, K.L., and Chappell, B.W., 1987, A-type granites: geochemical characteristics, discrimination and petrogenesis. Contributions to Mineralogy and Petrology, v. 95, p. 407-419. | `GaAlCao` |
| Ga-Al vs Ce | Whalen, J.B., Currie, K.L., and Chappell, B.W., 1987, A-type granites: geochemical characteristics, discrimination and petrogenesis. Contributions to Mineralogy and Petrology, v. 95, p. 407-419. | `GaAlCe` |
| Ga-Al vs Nb | Whalen, J.B., Currie, K.L., and Chappell, B.W., 1987, A-type granites: geochemical characteristics, discrimination and petrogenesis. Contributions to Mineralogy and Petrology, v. 95, p. 407-419. | `GaAlNb` |
| Ga-Al vs Y | Whalen, J.B., Currie, K.L., and Chappell, B.W., 1987, A-type granites: geochemical characteristics, discrimination and petrogenesis. Contributions to Mineralogy and Petrology, v. 95, p. 407-419. | `GaAlY` |
| Ga-Al vs Zn | Whalen, J.B., Currie, K.L., and Chappell, B.W., 1987, A-type granites: geochemical characteristics, discrimination and petrogenesis. Contributions to Mineralogy and Petrology, v. 95, p. 407-419. | `GaAlZn` |
| Ga-Al vs Zr | Whalen, J.B., Currie, K.L., and Chappell, B.W., 1987, A-type granites: geochemical characteristics, discrimination and petrogenesis. Contributions to Mineralogy and Petrology, v. 95, p. 407-419. | `GaAlZr` |

## Spider normalisations


### Chondrite

| Normalisation | Elements | Reference |
|---|---|---|
| Chondrite (Sun, 1980) | Cs Pb Rb Ba Th U Ta Nb K La Ce Sr Nd P Sm Zr Ti Y | Sun, 1980 Sun S.S., 1980, Lead isotopic study of young volcanic rocks from mid-ocean ridges, ocean islands and island arcs, Phil. Trans R. Soc., A297, 409-445. |
| Chondrite (Thompson, 1982) | Ba Rb Th K Nb Ta La Ce Sr Nd P Sm Zr Hf Ti Tb Y Tm Yb | Thompson, 1982 From Rollinson (1993): Using Geochemical Data. page 143 |
| Chondrite (Wood, 1979) | Rb K Th Ta Nb Ba La Ce Sr Hf Zr P Ti Sm Y Lu Sc V Mn Fe Cr Co Ni | Wood et al, 1979 From Rollinson (1993): Using Geochemical Data. page 143 |
| Ni-Cu-PGE C1 Chondrite (Anders and Grevesse, 1989) | Ni Cu Os Ir Ru Rh Pt Pd Au Ag | Anders & Grevesse, 1989 |
| PGE C1 Chondrite (Naldrett and Duke, 1980) | Os Ir Ru Rh Pt Pd Au | Naldrett & Duke, 1980 From Rollinson (1993): Using Geochemical Data. page 151 |
| PGE C1 Chondrite (Sun, 1982) | Os Ir Pt Pd Au Re | Sun, 1982 From Rollinson (1993): Using Geochemical Data. page 151 |
| REE Chondrite (Haskin et al, 1968) | La Ce Pr Nd Sm Eu Gd Tb Ho Er Tm Yb Lu | Haskin et al, 1968 From Rollinson (1993): Using Geochemical Data. page 134 |
| REE Chondrite (Taylor & McLennan, 1985) | La Ce Pr Nd Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Y | Taylor & McLennan, 1985 From Rollinson (1993): Using Geochemical Data. page 134 |
| REE Chondrite (Wakita, 1971) | La Ce Pr Nd Sm Eu Gd Tb Dy Ho Er Tm Yb Lu | Wakita et al, 1971 From Rollinson (1993): Using Geochemical Data. page 134 |
| Transition Metals Chondrite (Langmuir et al, 1977) | Sc Ti V Cr Mn Co Ni Cu Zn | Langmuir et al, 1977 From Rollinson (1993): Using Geochemical Data. page 154 |

### CRM / Geostats (Molybdenum)

| Normalisation | Elements | Reference |
|---|---|---|
| GMO-03 | S Cu Ag Pb Mo Zn As Sb W Bi | GMO-03: certified values from the Geostats Pty Ltd certificate of analysis (https://www.geostats.com.au). |
| GMO-04 | S Cu Ag Pb Mo Zn As Sb W Bi | GMO-04: certified values from the Geostats Pty Ltd certificate of analysis (https://www.geostats.com.au). |
| GMO-10 | S Cu Ag Pb Mo Zn As Sb W Bi | GMO-10: certified values from the Geostats Pty Ltd certificate of analysis (https://www.geostats.com.au). |
| GMO-11 | S Cu Ag Pb Mo Zn As Sb W Bi | GMO-11: certified values from the Geostats Pty Ltd certificate of analysis (https://www.geostats.com.au). |

### CRM / Geostats (REE)

| Normalisation | Elements | Reference |
|---|---|---|
| GRE-01 | Ti Zr P Sc Y Nb La Ce Pr Nd Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Ta | GRE-01: certified values from the Geostats Pty Ltd certificate of analysis (https://www.geostats.com.au). |
| GRE-02 | Ti Zr P Sc Y La Ce Pr Nd Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Ta | GRE-02: certified values from the Geostats Pty Ltd certificate of analysis (https://www.geostats.com.au). |
| GRE-04 | Ti Zr P Sc Y Nb La Ce Pr Nd Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Ta | GRE-04: certified values from the Geostats Pty Ltd certificate of analysis (https://www.geostats.com.au). |
| GRE-05 | Sn Zr Li Be Ga Y Nb La Ce Pr Nd Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Hf Ta W Th U | GRE-05: certified values from the Geostats Pty Ltd certificate of analysis (https://www.geostats.com.au). |

### CRM / OREAS (Blanks, Lithochem, Soil)

| Normalisation | Elements | Reference |
|---|---|---|
| OREAS21f | Ag Al Ba Be Bi Cd Ce Co Cr Cs Cu Fe Ga Hf In K La Li Mg Mn Mo Na Nb Ni P Rb Re S Sb Se Sn Sr Ta Te Th Ti Tl U W Y Zn Zr | OREAS21f: certified values from the OREAS certificate of analysis, Ore Research & Exploration Pty Ltd (https://www.oreas.com). |
| OREAS22d | Cu Fe Ti Mn Mo Nb Zr V Y Zn | OREAS22d: certified values from the OREAS certificate of analysis, Ore Research & Exploration Pty Ltd (https://www.oreas.com). |
| OREAS24b | Al Ca Fe K Mg Si Ti S Mn Cu Pb Mo Zn Sr Zr Cr V Rb Y Nb Th U | OREAS24b: certified values from the OREAS certificate of analysis, Ore Research & Exploration Pty Ltd (https://www.oreas.com). |
| OREAS24c | Al Ca Fe K Mg Ti Mn Cu Ni Sr Zr Cr P V Co Rb Y | OREAS24c: certified values from the OREAS certificate of analysis, Ore Research & Exploration Pty Ltd (https://www.oreas.com). |
| OREAS25a | Al Ca Fe K Si Ti Mn Cu Pb Ni Sr Zr V Rb Y Nb Th U | OREAS25a: certified values from the OREAS certificate of analysis, Ore Research & Exploration Pty Ltd (https://www.oreas.com). |
| OREAS45d | Al Ca Fe K Si Ti Mn Cu Pb Ni Sr Zr Cr V As Rb Y Nb Th U | OREAS45d: certified values from the OREAS certificate of analysis, Ore Research & Exploration Pty Ltd (https://www.oreas.com). |
| OREAS45e | Al Fe K Si Ti Mn Cu Ni Sr Zr Cr V Co As Rb Y Th U | OREAS45e: certified values from the OREAS certificate of analysis, Ore Research & Exploration Pty Ltd (https://www.oreas.com). |
| OREAS46 | Al Ba Be Ca Ce Co Cr Cs Dy Er Eu Fe Ga Gd Hf Ho K La Lu Mg Mn Mo Na Nb Nd Ni P Pr Rb Sc Si Sm Sr Ta Tb Th Ti Tm U V W Y Yb Zr | OREAS46: certified values from the OREAS certificate of analysis, Ore Research & Exploration Pty Ltd (https://www.oreas.com). |

### CRM / OREAS (Copper)

| Normalisation | Elements | Reference |
|---|---|---|
| OREAS100a | Fe K Ti Mn Cu Ni Mo Y Th U | OREAS100a: certified values from the OREAS certificate of analysis, Ore Research & Exploration Pty Ltd (https://www.oreas.com). |
| OREAS101b | Fe K Mg Ti Mn Cu Mo P Y Th U | OREAS101b: certified values from the OREAS certificate of analysis, Ore Research & Exploration Pty Ltd (https://www.oreas.com). |
| OREAS102a | Fe K Mg Ti Mn Cu Mo Co Y Th U | OREAS102a: certified values from the OREAS certificate of analysis, Ore Research & Exploration Pty Ltd (https://www.oreas.com). |
| OREAS901 | Al Ca Fe K Mn Cu Pb Ni Zn Sr Zr Cr V Co As Rb Y U | OREAS901: certified values from the OREAS certificate of analysis, Ore Research & Exploration Pty Ltd (https://www.oreas.com). |
| OREAS902 | Al Ca Fe K Mg S Mn Cu Pb Ni Mo Sr Zr Cr V Co As Rb Y Bi Th U | OREAS902: certified values from the OREAS certificate of analysis, Ore Research & Exploration Pty Ltd (https://www.oreas.com). |
| OREAS903 | Al Ca Fe K Ti S Mn Cu Ni Mo Zn Sr Zr Cr P V Co As Y Bi Th U | OREAS903: certified values from the OREAS certificate of analysis, Ore Research & Exploration Pty Ltd (https://www.oreas.com). |
| OREAS904 | Al Fe K S Mn Cu Ni Zn Sr Zr Cr P V Co As Rb Y U | OREAS904: certified values from the OREAS certificate of analysis, Ore Research & Exploration Pty Ltd (https://www.oreas.com). |

### CRM / OREAS (Copper-Gold)

| Normalisation | Elements | Reference |
|---|---|---|
| OREAS501b | Al Ca Fe K Mg Ti S Mn Cu Pb Ni Mo Zn Sr Cr P V As Rb Y Nb Th U | OREAS501b: certified values from the OREAS certificate of analysis, Ore Research & Exploration Pty Ltd (https://www.oreas.com). |
| OREAS502b | Al Ca Fe K Mg Ti S Mn Cu Pb Ni Mo Zn Sr Zr P V Co As Rb Y Nb Th U | OREAS502b: certified values from the OREAS certificate of analysis, Ore Research & Exploration Pty Ltd (https://www.oreas.com). |
| OREAS503b | Al Ca Fe K Mg Ti S Mn Cu Pb Ni Mo Zn Sr Zr Cr V As Se Rb Y Nb Th | OREAS503b: certified values from the OREAS certificate of analysis, Ore Research & Exploration Pty Ltd (https://www.oreas.com). |
| OREAS504b | Al Ca Fe K Mg Ti S Mn Cu Pb Ni Mo Zn Sr Zr Cr V Co As Se Rb Y Nb Th U | OREAS504b: certified values from the OREAS certificate of analysis, Ore Research & Exploration Pty Ltd (https://www.oreas.com). |

### CRM / OREAS (Iron)

| Normalisation | Elements | Reference |
|---|---|---|
| OREAS40 | Al Ca Fe K Mg Si Ti S Mn P V | OREAS40: certified values from the OREAS certificate of analysis, Ore Research & Exploration Pty Ltd (https://www.oreas.com). |
| OREAS401 | Al Ca Fe Si Ti S P | OREAS401: certified values from the OREAS certificate of analysis, Ore Research & Exploration Pty Ltd (https://www.oreas.com). |
| OREAS402 | Al Ca Fe Si Ti Cr P | OREAS402: certified values from the OREAS certificate of analysis, Ore Research & Exploration Pty Ltd (https://www.oreas.com). |
| OREAS403 | Al Ca Fe Mg Si Ti Cr P V | OREAS403: certified values from the OREAS certificate of analysis, Ore Research & Exploration Pty Ltd (https://www.oreas.com). |
| OREAS404 | Al Ca Fe K Mg Na Si Ti S Mn Cu Pb Ni Zn Sr Ba Cl Zr Cr P V As | OREAS404: certified values from the OREAS certificate of analysis, Ore Research & Exploration Pty Ltd (https://www.oreas.com). |
| OREAS405 | Al Ca Cr Fe K Si Ti Mn P S | OREAS405: certified values from the OREAS certificate of analysis, Ore Research & Exploration Pty Ltd (https://www.oreas.com). |
| OREAS406 | Al Ca Fe Si Ti Mn P | OREAS406: certified values from the OREAS certificate of analysis, Ore Research & Exploration Pty Ltd (https://www.oreas.com). |

### CRM / OREAS (Nickel)

| Normalisation | Elements | Reference |
|---|---|---|
| OREAS13b | Al Ca Fe K Mg Si Ti S Mn Cu Ni Mo Zn Sr Zr Cr P V As | OREAS13b: certified values from the OREAS certificate of analysis, Ore Research & Exploration Pty Ltd (https://www.oreas.com). |
| OREAS182 | Al Ca Fe Mg Si Ti Mn Cu Ni Zn Cr | OREAS182: certified values from the OREAS certificate of analysis, Ore Research & Exploration Pty Ltd (https://www.oreas.com). |
| OREAS187 | Al Ca Fe Mg Si Ti Mn Cu Ni Zn Cr | OREAS187: certified values from the OREAS certificate of analysis, Ore Research & Exploration Pty Ltd (https://www.oreas.com). |
| OREAS70b | Al Ca Fe K Mg Si Ti S Mn Cu Sn Ag Pb Ni Mo Zn Sr Ba Zr Cr P V Co As Rb Y Nb Cd Sb Cs La Pr Nd Ta W Bi Th U | OREAS70b: certified values from the OREAS certificate of analysis, Ore Research & Exploration Pty Ltd (https://www.oreas.com). |
| OREAS72b | Al Ca Fe K Mg Si Ti S Mn Cu Pb Ni Mo Zn Sr Zr Cr V As Rb Y Nb | OREAS72b: certified values from the OREAS certificate of analysis, Ore Research & Exploration Pty Ltd (https://www.oreas.com). |
| OREAS73b | Al Ca Fe K Mg Si Ti S Mn Cu Pb Ni Zn Sr Zr Cr V As Rb Y Th | OREAS73b: certified values from the OREAS certificate of analysis, Ore Research & Exploration Pty Ltd (https://www.oreas.com). |
| OREAS74b | Al Ca Fe K Mg Si Ti S Mn Cu Pb Ni Zn Sr Zr Cr V As Se Rb Y Th U | OREAS74b: certified values from the OREAS certificate of analysis, Ore Research & Exploration Pty Ltd (https://www.oreas.com). |
| OREAS75b | Al Ca Fe K Mg Si Ti S Mn Cu Pb Ni Zn Sr Zr Cr V As Se Rb Y Th | OREAS75b: certified values from the OREAS certificate of analysis, Ore Research & Exploration Pty Ltd (https://www.oreas.com). |
| OREAS76b | Al Ca Fe K Mg Si Ti S Mn Cu Pb Ni Zn Sr Zr Cr V As Se Rb Y Th U | OREAS76b: certified values from the OREAS certificate of analysis, Ore Research & Exploration Pty Ltd (https://www.oreas.com). |

### CRM / OREAS (Pb-Zn)

| Normalisation | Elements | Reference |
|---|---|---|
| OREAS131b | Al Ca Fe Mg Si S Cu Ag Pb Zn As Cd Sb | OREAS131b: certified values from the OREAS certificate of analysis, Ore Research & Exploration Pty Ltd (https://www.oreas.com). |
| OREAS132b | Al Ca Fe Mg Si S Cu Ag Pb Zn As Cd Sb | OREAS132b: certified values from the OREAS certificate of analysis, Ore Research & Exploration Pty Ltd (https://www.oreas.com). |
| OREAS133b | Al Ca Fe Mg Si S Cu Ag Pb Zn As Cd Sb | OREAS133b: certified values from the OREAS certificate of analysis, Ore Research & Exploration Pty Ltd (https://www.oreas.com). |
| OREAS134b | Al Ca Fe Mg Si S Cu Ag Pb Zn As Cd Sb | OREAS134b: certified values from the OREAS certificate of analysis, Ore Research & Exploration Pty Ltd (https://www.oreas.com). |
| OREAS36 | Fe S Mn Cu Pb Zn As | OREAS36: certified values from the OREAS certificate of analysis, Ore Research & Exploration Pty Ltd (https://www.oreas.com). |
| OREAS37 | Fe S Mn Cu Pb Zn As | OREAS37: certified values from the OREAS certificate of analysis, Ore Research & Exploration Pty Ltd (https://www.oreas.com). |
| OREAS38 | Fe S Mn Cu Pb Zn As | OREAS38: certified values from the OREAS certificate of analysis, Ore Research & Exploration Pty Ltd (https://www.oreas.com). |
| OREAS623 | Ag Al As Ba Bi Ca Cd Ce Co Cr Cs Cu Fe Ga In K La Li Mg Mn Mo Nb Nd Pb Pr Rb S Sb Si Sr Th Ti Tl U W Y Yb Zn | OREAS623: certified values from the OREAS certificate of analysis, Ore Research & Exploration Pty Ltd (https://www.oreas.com). |
| OREAS625 | Al As Ba Bi Ca Cd Ce Co Cs Cu Dy Er Eu Fe Ga Gd Ge Ho In K La Li Lu Mg Mn Mo Nb Nd P Pb Pr Rb S Sb Si Sm Sr Tb Th Ti Tl Tm U V W Y Yb Zn | OREAS625: certified values from the OREAS certificate of analysis, Ore Research & Exploration Pty Ltd (https://www.oreas.com). |

### CRM / OREAS (REE)

| Normalisation | Elements | Reference |
|---|---|---|
| OREAS460 | Al Ca Ce Dy Er Eu Fe Gd Ho La Lu Mg Mn Nb Nd P Pr Sc Si Sm Tb Th Tm U Y Yb | OREAS460: certified values from the OREAS certificate of analysis, Ore Research & Exploration Pty Ltd (https://www.oreas.com). |
| OREAS461 | Al Ca Ce Dy Er Eu Fe Gd Ho La Lu Mg Mn Nb Nd P Pr Sc Si Sm Tb Th Tm U Y Yb | OREAS461: certified values from the OREAS certificate of analysis, Ore Research & Exploration Pty Ltd (https://www.oreas.com). |
| OREAS462 | Al Ca Ce Dy Er Eu Fe Gd Ho La Lu Mg Mn Nb Nd P Pr Sc Si Sm Tb Th Tm U Y Yb | OREAS462: certified values from the OREAS certificate of analysis, Ore Research & Exploration Pty Ltd (https://www.oreas.com). |
| OREAS463 | Al Ca Ce Dy Er Eu Fe Gd Ho La Lu Mg Mn Nb Nd P Pr Sc Si Sm Tb Th Tm U Y Yb | OREAS463: certified values from the OREAS certificate of analysis, Ore Research & Exploration Pty Ltd (https://www.oreas.com). |
| OREAS464 | Al Ca Ce Dy Er Eu Fe Gd Ho La Lu Mg Mn Nb Nd P Pr Sc Si Sm Tb Th Tm U Y Yb | OREAS464: certified values from the OREAS certificate of analysis, Ore Research & Exploration Pty Ltd (https://www.oreas.com). |
| OREAS465 | Al Ca Ce Dy Er Eu Fe Gd Ho La Lu Mg Mn Nb Nd P Pr Sc Si Sm Tb Th Tm U Y Yb | OREAS465: certified values from the OREAS certificate of analysis, Ore Research & Exploration Pty Ltd (https://www.oreas.com). |

### CRM / OREAS (Uranium)

| Normalisation | Elements | Reference |
|---|---|---|
| OREAS105 | K La Ce Pr Nd Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Th U | OREAS105: certified values from the OREAS certificate of analysis, Ore Research & Exploration Pty Ltd (https://www.oreas.com). |
| OREAS120 | Al Fe K Si Ti Mn Pb Mo Sr Zr Cr V Rb Y Nb Th U | OREAS120: certified values from the OREAS certificate of analysis, Ore Research & Exploration Pty Ltd (https://www.oreas.com). |
| OREAS122 | Al Ca Fe K Mg Si Ti Mn Cu Sn Pb Ni Mo Zn Sr Ba Zr P Li Be Sc V Co Ga Rb Y Nb In Cs La Ce Pr Nd Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Hf Ta Tl Th U | OREAS122: certified values from the OREAS certificate of analysis, Ore Research & Exploration Pty Ltd (https://www.oreas.com). |
| OREAS123 | Al Ca Fe K Si Ti Mn Pb Ni Mo Zn Sr Cr P V As Rb Y Nb Th U | OREAS123: certified values from the OREAS certificate of analysis, Ore Research & Exploration Pty Ltd (https://www.oreas.com). |
| OREAS124 | Al Ca Fe K Si Ti Mn Pb Mo Zn Sr Zr Cr P V Rb Y Nb Sb Th U | OREAS124: certified values from the OREAS certificate of analysis, Ore Research & Exploration Pty Ltd (https://www.oreas.com). |

### Crust

| Normalisation | Elements | Reference |
|---|---|---|
| Av Abundance Basalt | Ag As Au B Ba Be Bi Br Cd Ce Cl Co Cr Cs Cu Dy Er Eu F Ga Gd Ge Hf Hg Ho I In La Li Lu Mn Mo Nb Nd Ni Pb Pd Pr Pt Rb Re Sb Sc Se Sm Sn Sr Ta Tb Te Th Ti Tl Tm U V W Y Yb Zn Zr | Levinson A. A., 1974 Introduction to Exploration Geochemistry Field Geologists' Manual, Third Revised Edition, 1995. Mongraph No. 9, p54-55 The Australian Institute of Mining and Metallurgy, Victoria, Australia |
| Av Abundance Earth Crust | Ag As Au B Ba Be Bi Br Cd Ce Cl Co Cr Cs Cu Dy Er Eu F Ga Gd Ge Hf Hg Ho I In Ir La Li Lu Mn Mo Nb Nd Ni Os Pb Pd Pr Pt Rb Re Rh Ru Sb Sc Se Sm Sn Sr Ta Tb Te Th Ti Tl Tm U V W Y Yb Zn Zr | Levinson A. A., 1974 Introduction to Exploration Geochemistry Field Geologists' Manual, Third Revised Edition, 1995. Mongraph No. 9, p54-55 The Australian Institute of Mining and Metallurgy, Victoria, Australia |
| Av Abundance Granite | Ag As Au B Ba Be Bi Br Cd Ce Cl Co Cr Cs Cu Dy Er F Ga Gd Ge Hf Hg Ho I In La Li Lu Mn Mo Nb Nd Ni Pb Pd Pr Pt Rb Re Sb Sc Se Sm Sn Sr Ta Tb Te Th Ti Tl U V W Y Yb Zn Zr | Levinson A. A., 1974 Introduction to Exploration Geochemistry Field Geologists' Manual, Third Revised Edition, 1995. Mongraph No. 9, p54-55 The Australian Institute of Mining and Metallurgy, Victoria, Australia |
| Av Abundance Granodiorite | Ag As Au B Ba Be Cd Ce Co Cr Cs Cu Dy Er Eu Ga Gd Ge Hf Hg Ho In La Li Mn Mo Nb Nd Ni Pb Pr Rb Sb Sc Sm Sn Sr Ta Tb Te Th Ti Tl Tm U V W Y Yb Zn Zr | Levinson A. A., 1974 Introduction to Exploration Geochemistry Field Geologists' Manual, Third Revised Edition, 1995. Mongraph No. 9, p54-55 The Australian Institute of Mining and Metallurgy, Victoria, Australia |
| Av Abundance Limestone | Ag As Au B Ba Be Br Cd Ce Cl Co Cr Cu Dy Er F Ga Gd Ge Hf Hg Ho I In La Li Mn Mo Nd Ni Pb Pr Rb Sc Se Sm Sn Sr Th Ti Tm U V W Y Yb Zn Zr | Levinson A. A., 1974 Introduction to Exploration Geochemistry Field Geologists' Manual, Third Revised Edition, 1995. Mongraph No. 9, p54-55 The Australian Institute of Mining and Metallurgy, Victoria, Australia |
| Av Abundance Shale | Ag As Au B Ba Be Bi Br Cd Ce Cl Co Cr Cs Cu Dy Er Eu F Ga Gd Ge Hf Hg Ho I In La Li Lu Mn Mo Nb Nd Ni Pb Pr Rb Sb Sc Se Sm Sn Sr Ta Tb Te Th Ti Tl Tm U V W Y Yb Zn Zr | Levinson A. A., 1974 Introduction to Exploration Geochemistry Field Geologists' Manual, Third Revised Edition, 1995. Mongraph No. 9, p54-55 The Australian Institute of Mining and Metallurgy, Victoria, Australia |
| Av Abundance Ultramafic | Ag As Au B Ba Bi Br Ce Cl Co Cr Cu Dy Er Eu F Ga Gd Ge Hf Ho I In La Lu Mn Mo Nb Nd Ni Pb Pd Pr Pt Sb Sc Sm Sn Sr Ta Tb Te Th Ti Tl Tm U V W Yb Zn Zr | Levinson A. A., 1974 Introduction to Exploration Geochemistry Field Geologists' Manual, Third Revised Edition, 1995. Mongraph No. 9, p54-55 The Australian Institute of Mining and Metallurgy, Victoria, Australia |
| Average Abundance Basalt REE (Hoatson et al, 2011) | La Ce Pr Nd Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Y | Hoatson, D. M., Jaireth, S., and Miezitis, Y. (2011). The major rare-earth-element deposits of Australia: Geological setting, exploration, and resources. Geoscience Australia. From table 2.3 Coded by Sugden Geoscience |
| Average Abundance Granite REE (Hoatson et al, 2011) | La Ce Pr Nd Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Y | Hoatson, D. M., Jaireth, S., and Miezitis, Y. (2011). The major rare-earth-element deposits of Australia: Geological setting, exploration, and resources. Geoscience Australia. From table 2.3 Coded by Sugden Geoscience |
| Average Abundance Syenite REE (Hoatson et al, 2011) | La Ce Pr Nd Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Y | Hoatson, D. M., Jaireth, S., and Miezitis, Y. (2011). The major rare-earth-element deposits of Australia: Geological setting, exploration, and resources. Geoscience Australia. From table 2.3 Coded by Sugden Geoscience |
| Average Continental Crust (Weaver and Tarney, 1984) | Rb Ba Th U K Nb La Ce Sr Nd P Hf Zr Sm Ti Tb Y Tm Yb | Weaver & Tarney 1984 From Rollinson (1993): Using Geochemical Data. page 144 |
| Average Continental Crust All (Rudnick and Gao, 2014) | Li Be B N F Na Mg Al Si P La S Cl K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Rb Sr Y Zr Nb Mo Ru Pd Ag Cd In Sn Sb I Cs Ba Ce Pr Nd Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Hf Ta W Re Os Ir Pt Au Hg Tl Pb Bi Th U | Rudnick, R.L., and S. Gao. ‘Composition of the Continental Crust'. In Treatise on Geochemistry, 1–51. Elsevier, 2014. http://dx.doi.org/10.1016/B978-0-08-095975-7.00301-6 |
| Average Continental Crust REE (Rudnick and Gao, 2014) | La Ce Pr Nd Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Y | Rudnick, R.L., and S. Gao. ‘Composition of the Continental Crust'. In Treatise on Geochemistry, 1–51. Elsevier, 2014. http://dx.doi.org/10.1016/B978-0-08-095975-7.00301-6 |
| Lower Continental Crust (Weaver and Tarney, 1984) | Rb Ba Th U K Nb La Ce Sr Nd P Hf Zr Sm Ti Tb Y Tm Yb | Weaver & Tarney 1984 From Rollinson (1993): Using Geochemical Data. page 144 |
| Upper Continental Crust (Taylor and McLennan, 1981) | Rb Ba Th U K Nb La Ce Sr Nd P Hf Zr Sm Ti Tb Y Tm Yb | Taylor & McLennan 1981 From Rollinson (1993): Using Geochemical Data. page 144 |

### Mantle

| Normalisation | Elements | Reference |
|---|---|---|
| Ni-Cu-PGE Primitive Mantle (Barnes and Maier, 1999) | Ni Os Ir Ru Rh Pt Pd Au Ag Cu | Barnes and Maier, 1999. Ni, Cu and Ag from Taylor and McLennan (1985), PGE = CI Chondrite (Anders and Grevesse, 1989) * 0.0070608 based on the Ir concentration in lherzolite. Barnes, S-J. and Maier, W.D. 1999. The fractionation of Ni, Cu and the noble metals in silicate and sulfide liquids. Dynamic Processes in Magmatic Ore Deposits and their application in mineral exploration. Edited par Keays, R.R., Lesher, C.M. Lightfoot, P.C. et Farrow, C.E.G. Geological Association of Canada, Short Course Volume 13, p.69-106. |
| Ni-Cu-PGE Primitive Mantle (Taylor and McLennan, 1985) | Ni Cu Os Ir Ru Rh Pt Pd Au Ag | Taylor and McLennan, 1985. The Continental Crust: Its Composition and Evolution, page 264. |
| Primordial Mantle (McDonough et al, 1992) | Cs Pb Rb Ba Th U K Ta Nb La Ce Pr Sr Nd Zr Hf Eu Sm Ti Gd Tb Dy Y Er Yb Lu Al2O3 V Sc | McDonough et al, 1992 McDonough, W.F., Ringwood, A.E., Sun, s-s., Jagoutz, E. and Hofmann, A.W., 1992b. K, Rb and Ce in the Earth and Moon and the evolution of the mantle of the Earth. Geochim. Cosochim. Act, 56:1001-1012 Vanadium value according to McDonough, W.F. and Frey, F.A. (1989). REE in upper mantle rocks. In: Geochemistry and mineralogy of rare Earth elements. Lipin, B. and McKay, G.R. (Editors), Mineralogical Society of America, Chelsea, Michigan. 99-145 |
| Primordial Mantle (Taylor and McLennan, 1985) | Cs Rb Ba Th U K Ta Nb La Ce Sr Nd Hf Zr Sm Ti Tb Y | Taylor & McLennan, 1985 From Rollinson (1993): Using Geochemical Data. page 143 |
| Primordial Mantle (Wood et al, 1979) | Cs Rb Ba Th U K Ta Nb La Ce Sr Nd P Hf Zr Sm Ti Tb Y | Wood et al, 1979; Ti from Wood et al, 1981 From Rollinson (1993): Using Geochemical Data. page 143 |
| Transition Metals Primitive Mantle (Jagoutz et al, 1979) | Sc Ti V Cr Mn Fe Co Ni Cu Zn | Jagoutz et al, 1979 From Rollinson (1993): Using Geochemical Data. page 154 |

### MORB, OIB

| Normalisation | Elements | Reference |
|---|---|---|
| MORB (Bevins et al, 1984) | Rb Ba K Th Ta Sr La Ce Nb Nd P Hf Zr Eu Ti Tb Y Yb Ni Cr | Bevins et al, 1984 From Rollinson (1993): Using Geochemical Data. page 143 |
| MORB (Pearce, 1983) | Sr K Rb Ba Th Ta Nb Ce P Zr Hf Sm Ti Y Yb Sc Cr | Pearce J.A., 1983, Role of the sub-continental lithosphere in magma genesis at active continental margins. In: Hawkesworth C.J. and Norry M.J. (eds.), Continental basalts and mantle xenoliths. Shiva, Nantwich, pp. 230-249. |
| REE Basic Lava (Hickey, Frey & Gerlach, 1986) | La Ce Nd Sm Eu Tb Yb Lu | Hickey, Frey and Gerlach, 1986. Multiple sources for basaltic arc rocks from the southern volcanic zone of the Andes: Trace element and isotopic evidence for contributions from subducted oceanic crust, mantle and continental crust. Journal of Geophysical Research, vol. 91, pp. 5963-5983. |

### Sedimentary

| Normalisation | Elements | Reference |
|---|---|---|
| Average European Shale REE (Haskin and Haskin, 1966) | La Ce Pr Nd Sm Eu Gd Tb Ho Er Tm Yb Lu Y | Haskin and Haskin, 1966 From Rollinson (1993): Using Geochemical Data. page 138 |
| Average Phanerozoic Limestone (Condie et al, 1991) | Al Ti Cr Mn Fe Ni Rb Sr Y Zr Nb Ba La Ce Eu Pb | Condie et al, 1991 From Rollinson (1993): Using Geochemical Data. page 149 |
| Average Phanerozoic Quartz Arenite (Boryta and Condie, 1990) | Al Sc Ti V Cr Fe Co Ni Sr Y Zr Nb Ba La Yb Hf Ta Th | Boryta & Condie, 1990 From Rollinson (1993): Using Geochemical Data. page 149 |
| Average Upper Crust for Sedimentary Rocks (Taylor and McLennan, 1981) | Na Al K Ca Sc Ti V Cr Mn Fe Co Ni Rb Sr Y Zr Nb Cs Ba La Ce Nd Sm Eu Tb Yb Lu Hf Pb Th U | Taylor & McLennan, 1981 From Rollinson (1993): Using Geochemical Data. page 149 |
| Average Upper Crust for Sedimentary Rocks REE (Taylor and McLennan, 1981) | La Ce Pr Nd Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Y | Taylor & McLennan, 1981 From Rollinson (1993): Using Geochemical Data. page 138 |
| MUQ REE (Kamber et al, 2005) | La Ce Pr Nd Sm Eu Gd Tb Dy Y Ho Er Tm Yb Lu | Kamber, B.S. et al., 2005. A new estimate for the composition of weathered young upper continental crust from alluvial sediments, Queensland, Australia. Geochimica et Cosmochimica Acta vol. 69 pp 1041-1058. Bolhar, R. et al., 2005. A trace element study of siderite-jasper banded iron formation in the 3.45 Ga Warrawoona Group, Pilbara Craton - Formation from hydrothermal fluids and shallow seawater. Precambrian Research vol 137. pp 93-114. |
| NASC for Sedimentary Rocks (Gromet et al, 1984) | Na Al K Ca Sc Ti Cr Mn Fe Co Ni As Br Rb Sr Zr Sb Cs Ba La Ce Nd Sm Eu Tb Yb Lu Hf Ta W Th U | Gromet et al, 1984 From Rollinson (1993): Using Geochemical Data. page 149 |
| NASC REE (Gromet et al, 1984 INAA) | La Ce Nd Sm Eu Tb Yb Lu | Gromet et al, 1984: INAA From Rollinson (1993): Using Geochemical Data. page 138 |
| NASC REE (Gromet et al, 1984) | La Ce Nd Sm Eu Gd Tb Dy Er Yb Lu | Gromet et al, 1984 From Rollinson (1993): Using Geochemical Data. page 138 |
| NASC REE (Haskin and Frey, 1966) | La Ce Pr Nd Sm Eu Gd Tb Ho Er Tm Yb Lu | Haskin & Frey, 1966 From Rollinson (1993): Using Geochemical Data. page 138 |
| NASC REE (Haskin and Haskin, 1966) | La Ce Pr Nd Sm Eu Gd Tb Ho Er Tm Yb Lu Y | Haskin & Haskin, 1966 From Rollinson (1993): Using Geochemical Data. page 138 |
| NASC REE (Haskin et al, 1968) | La Ce Pr Nd Sm Eu Gd Tb Ho Er Tm Yb Lu | Haskin et al, 1968 From Rollinson (1993): Using Geochemical Data. page 138 |
| PAAS REE (McLennan, 1989) | La Ce Pr Nd Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Y | McLennan, 1989 From Rollinson (1993): Using Geochemical Data. page 138 |
