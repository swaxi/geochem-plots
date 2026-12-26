![icon](icon_sm.png) 
# Geochemistry Plotting Tools

_November 2026 - version 1.0.1_

## 🎬 Introduction video

[![Geochemistry Plotting Tools - promotion video](videos/GeochemistryPlottingTools_promo_thumbnail.jpg)](videos/GeochemistryPlottingTools_promo.mp4)

▶️ **[Watch the Geochemistry Plotting Tools introduction video](videos/GeochemistryPlottingTools_promo.mp4)** · Subtitles: [English](videos/GeochemistryPlottingTools_promo.en.srt) | [Français](videos/GeochemistryPlottingTools_promo.fr.srt)

<sub>To display the subtitles, download the video together with its `.srt` file(s) into the same folder and open it in a player such as VLC.</sub>

A geochemistry plotting tool for QGIS that plot geochemical data straight from QGIS point layers.
 Supports:
 - spider diagrams with a choice of normalisations,
 - REE shape coefficients (λ0-λ4, O'Neill 2016) written to the attribute table,
 - tectonic discrimination and rock classification diagrams,
 - mineral classification plots, petrophysics cross-plots,
 - custom XY and ternary plots built from any element, oxide or numeric field; 
 - interactive plots linked to the map: selecting points on a plot selects them on the map, and the other way round, and plot styles can be shared with the layer's symbology,
 - advanced plotting options: samples can be grouped and styled by category, sized by a field (bubble plots), and summarised with category statistics (mean, median, IQR), 
 - automatic element and oxide field recognision and conversion to common units.
 
 Firstly developed for the UWA EART3343 lab exercises.

# Changelog 1.0.1

      *Unreleased (branch 2701_JP):* plot text now uses Arial explicitly, with DejaVu Sans as fallback, with the same settings as Stereoplot and Crustal Flow Mode. Previously the font depended on whether Stereoplot was loaded. New **Colour by** option under Layer Selection, to colour the samples of every plot by a numeric field with a continuous colour ramp (see [Colour by value](#colour-by-value-all-tabs)).

      * A style template loaded in a plot's Style panel now becomes the default style of every new or regenerated plot for the rest of the session (shown as *Session style* under Layer Selection), until another template is loaded, **Reset** is clicked, or it is cleared with **✕**; previously every new plot went back to the default palette
      * New **Title prefix** field (Layer Selection): a header added above the auto-generated title of every plot generated afterwards (type `\n` for a header of several lines), kept until QGIS is closed, so it no longer needs to be edited on each plot
      * **Copy Labels** now copies the labels as an expression, e.g. `"Sample" IN ('TAR4-S001', 'TAR4-S005', 'TAR4-S011')`, ready to paste into a filter or below a figure, instead of one label per line
      * **Clear Filter** no longer removes a filter by accident: it gives back the filter the layer had before **Filter Layer to Selected** (after confirmation), and a filter not set by the plugin is only removed after a warning showing it
      * Fix the hover tooltip (and clicks and area selections) picking points and lines of categories hidden in the Style panel, on all plots
      * Fix Spider diagram legends showing filled symbols while the sample lines use open ones: spider categories now default to hollow symbols, used alike by the lines, the legend and the Style panel
      * Fix the plugin opening on the layer used last time instead of the layer selected in the QGIS Layers panel, after the first opening of a session
      * Custom XY: total-iron oxides (Fe2O3-T, FeO-T) are now labelled in wt%, not ppm, in the axis labels and plot title (the plotted values were already in wt%)
      * Category legends no longer overflow the figure: the number of legend columns is chosen to fit the figure width instead of up to 6 whatever the length of the category names; when the plot window is narrowed (e.g. by the docked Style panel) the legend's columns and text size are adjusted to fit, it hangs just below the x-axis labels, and the bottom margin is raised so every legend row stays inside the figure; all this is recomputed whenever the plot window is resized
      * Axis and tick labels are no longer cut at the edges of the plot window: the layout is redone for the window's size whenever it is resized
      * Spider diagram: the y-axis label now shows only the normalising reservoir (e.g. "Sample / Chondrite"), the full reference being already given in the title
      * README: introduction video (English and French subtitles), refreshed screenshots of the current interface, and new screenshots of the Custom Ternary, Minerals and Petrophysics tabs, the Style panel, shared symbology, statistics overlays and bubble plots

Full changelog: <a href="https://github.com/swaxi/geochem-plots/blob/main/metadata.txt">Metadata</a>

## Installation
### *Installing Dependencies with qpip (Recommended)*
**Geochemistry Plotting Tools** relies on several Python packages (`numpy`, `matplotlib`) that are not always included in a standard QGIS installation. To simplify dependency management, the plugin supports installation through **qpip**, the QGIS Python package manager.

Before installing **Geochemistry Plotting Tools**, it is recommended to:
1. Install the **qpip** plugin from the QGIS Plugin Manager.
2. Allow **qpip** to install any missing dependencies automatically when prompted by the **Geochemistry Plotting Tools** plugin (or any other plugin with depedencies).

Using **qpip** ensures that all Python dependencies are installed within the active QGIS environment and avoids conflicts with system-wide Python installations. The plugin only declares minimum versions (`numpy>=1.21`, `matplotlib>=3.5`), the same as the other `swaxi` QGIS plugins (GEOL-QMAPS, Stereoplot), and no upper limits: QGIS's own bundled numpy/matplotlib (e.g. numpy 2.x in QGIS 3.44 and QGIS 4) already satisfy them, so qpip normally has nothing to install and never replaces the packages QGIS ships.

> **Important:** If the **Geochemistry Plotting Tools** plugin fails to start or reports missing Python modules, first verify that qpip is installed and that all required dependencies have been successfully installed. In most cases, dependency-related issues can be resolved by reinstalling the missing packages through qpip and restarting QGIS.

### *4.2. Geochemistry Plotting Tools QGIS Plugin* 
* The current plugin version and further releases will be made avalaible in the QGIS Plugin Manager Repository.

* Open the QGIS Plugin Manager.

* Switch to the **`All`** tab and search for the plugin name in the search bar.
  
* Select the plugin and click on **Install Plugin**


## Quick Start

1. Load a vector point layer with geochemical data
2. Click the **Geochemistry Plotting Tools** button in the toolbar (or menu) to open the dockable panel

![Spider Plots](tab1.png)

4. Under **Layer Selection**, choose your **Layer** (the layer selected in the QGIS **Layers** panel is picked automatically each time the plugin is opened, if it's suitable for the plugin), the **Category** field to colour/group samples by (or `(none)` to plot everything with a single symbol - see [Categories and styling](#categories-and-styling)), and optionally an **Add label** field. Fields with an alias are listed as `alias (fieldname)`. Tick **Use layer symbology** to reuse the map's category colours and symbols (see [Sharing symbology with the QGIS map](#sharing-symbology-with-the-qgis-map)). Optionally, type a **Title prefix** (e.g. a project or area name): it is added above the auto-generated title of every plot generated from then on (type `\n` to start a new line), and kept until QGIS is closed
5. Pick a plot tab - **Spider, Discrimination/Classification, Custom XY, Custom Ternary, Minerals** or **Petrophysics** (see [Tabs](#tabs) below for what each one offers)

![Discrimination/Classification](tab2.png)

![Custom XY](tab3.png)

6. Select samples to plot, using any of:
   - The **Samples** list in the plugin (multi-select as usual). When a **Category** field is chosen, each category is listed once with its sample count, and selecting it selects all of its samples. Rows you tick also select those samples on the map and on open plots
   - The QGIS **Select Features** tool on the map, after selecting the layer in the **QGIS Layers** panel (the list follows it automatically)
   - The **All** button to select every feature, which also clears any QGIS selection (combine with a layer filter to narrow this down first). All samples are selected by default when the layer has no QGIS selection, so you can click **Generate Plot** straight away

_Samples selected on the map with the QGIS **Select Features** tool (red) are highlighted on the plot_
![Map selection](map2plot.png)

7. Click **Generate Plot**
8. Use the plot window's toolbar to save the plot (Save icon: PNG, PDF, SVG...) or copy it to the clipboard (**Copy PNG**)
9. Click **None** to untick every row of the Samples list, e.g. before ticking a few categories (any QGIS selection stays until you tick a row)

## Tabs

On every tab the options are grouped into sections (e.g. **Normalization and Elements**, **Display**, **Bubble Size**, **X-Axis**). Click a section's header to collapse or expand it, which shortens the panel so the Samples list and buttons stay in view. Drag the thin bar under a section to change its height (the section scrolls if it becomes shorter than its contents), and double-click the bar to reset it to its natural size.

The plugin window itself is made of three main groups - **Layer Selection**, **Plot Options** (the tabs) and **Samples** - each with a darker header you can click to collapse or expand it, separated by two draggable bars so you can trade height between them (each group scrolls if it is made smaller than its contents). The window automatically re-fits whenever you collapse, expand or resize a group or section, or switch tab: every open group gets just the height its contents need, and all the remaining space goes to the Samples list, which grows to show more samples (or to Plot Options if Samples is collapsed).

### Spider
- **Normalize** - choose a reference composition to normalise against: 4 chondrite datasets (Sun & McDonough 1989, McDonough & Sun 1995, Boynton 1984, Nakamura 1974), 2 primitive mantle datasets (Sun & McDonough 1989, McDonough & Sun 1995), OIB and N-MORB/E-MORB (Sun & McDonough 1989), 2 depleted mantle datasets (Salters & Stracke 2004, Workman & Hart 2005), and 2 upper continental crust datasets (Rudnick & Gao 2003, Taylor & McLennan 1985)
- **Elements** - REE only (La-Lu), Extended (Ba-Yb, 19 trace elements) or Extended Alt (Cs-Lu, 27 trace elements)
- **Legend** / **Markers** checkboxes
- Y-axis is always log-scaled; oxide fields (e.g. `TiO2`) are automatically converted to their elemental ppm equivalent for normalisation
- **REE Shape Coefficients** - see [REE shape coefficients (λ0-λ4)](#ree-shape-coefficients-λ0-λ4)
- [Bubble Size](#bubble-size-all-tabs) section to scale each sample's line markers by an extra field

### Discrimination/Classification
- Plot-type drop-down with 9 diagrams: TAS plutonic (Wilson 1989) and volcanic (Cox et al. 1979), Zr/Ti vs Nb/Y (Pearce 1996), Zr/TiO₂ vs Nb/Y (Winchester & Floyd 1977; Zr and TiO₂ both in ppm), Zr/4-Nb×2-Y ternary (Meschede 1986), Geochemical Differentiation of Sedimentary Rocks ternary (Hasterok et al. 2018, after Mason 1966), Nb vs Y (Pearce et al. 1984), Rb vs Y+Nb (Pearce et al. 1984), Ti vs Zr (Pearce & Cann 1973)
- **Field Legend** shows the diagram's named fields; **Category Legend** shows sample categories
- [Bubble Size](#bubble-size-all-tabs) section
- **Add Classification Field to Layer** (in the Samples panel) writes the field name each point falls into (or void) back to the layer, for the currently selected diagram

### Custom XY
Split into two sub-tabs:
- **Plot Setup**: X-Axis and Y-Axis, each with a Numerator and an optional Denominator picked from ~70 built-in elements/oxides (or `1 (none)` for no denominator) - see [Adding fields together](#adding-fields-together-custom-xy-custom-ternary-and-bubble-size), plus **Show all numeric fields (including data different from concentrations)** to pick literal layer field names instead; **REE Normalization** (same reference datasets as Spider); **Linear/Log** scale per axis; **Legend**/**Markers**; [Bubble Size](#bubble-size-all-tabs)
- **Data Preprocessing**: handling for negative, below-detection-limit-coded values - see [Below-detection-limit values](#below-detection-limit-values-custom-xy-only)

### Custom Ternary
- Three apexes (A: top, B: bottom-left, C: bottom-right), each with a Numerator/Denominator pair from the same element/oxide list as Custom XY (several entries can be ticked and added together - see [Adding fields together](#adding-fields-together-custom-xy-custom-ternary-and-bubble-size))
- **Show all numeric fields (including data different from concentrations)** toggle
- **Linear/Log** scale, shared by the three apexes: **Log** plots log10(value) before they are normalised. If any plotted sample has a value below 1 in A, B or C (plain log10 would make it negative, which a ternary can't show), log10(1 + value) is used for all three apexes instead; the apex labels show which one was used
- **Legend** / **Markers** checkboxes
- [Bubble Size](#bubble-size-all-tabs) section

![Custom Ternary](tab_ternary.png)

### Minerals
- Plot-type drop-down (currently one scheme: Apatite – Sr/Y vs ΣLREE (La+Ce+Pr+Nd) – O’Sullivan et al. (2020); more classification schemes can be added here in future)
- **Field Legend** / **Category Legend** checkboxes
- [Bubble Size](#bubble-size-all-tabs) section
- **Add Classification Field to Layer** also works from this tab, for the selected classification scheme

![Minerals](tab_minerals.png)

### Petrophysics
- **X-Axis (Density)**: Field picker + units (No Scaling, CGS, or SI [÷1000])
- **Y-Axis (Magnetic Susceptibility)**: Field picker + units (No Scaling, CGS [×4π], SI, or SI ×10⁻³)
- Y-axis is always log-scaled
- **Legend** / **Markers** checkboxes
- [Bubble Size](#bubble-size-all-tabs) section

![Petrophysics](tab_petrophysics.png)

## Features available on every tab

### Categories and styling

The **Category** field (Layer Selection) groups and colours samples. Choose `(none) - plot all points with one symbol` to skip categorisation and plot every selected sample identically.

Each category in a plot's legend and Style panel is followed by its sample count, **n=x/y**: *y* is the number of selected samples in that category and *x* the number actually plotted. They differ when some samples lack a variable the plot needs (e.g. no Y on a Nb/Y diagram); on Spider diagrams, missing elements leave gaps in a sample's line, and a sample counts as plotted if any of it is visible (one usable element with markers on, two adjacent ones with markers off). Plot titles give the total number of samples plotted.

Every generated plot opens alongside a **Style** panel docked to the plot window, listing each category with a visibility checkbox, a drawing-order spinbox and a **Style…** button. The Style… dialog changes a category's symbol shape, size, colour, transparency and fill (**full** or **hollow** - white fill with a coloured outline) live. The drawing-order spinbox controls that category's z-stack position, so overlapping categories can be reordered without regenerating the plot. The panel's **Style Management** section lets you Save, Load, Reset or Delete named style templates, stored per QGIS project so they can be re-applied to future plots. A template you **Load** also becomes the default style of every new or regenerated plot for the rest of the session (shown as *Session style* under Layer Selection), until you load another one, click **Reset**, or click **✕** next to it; it applies to the categories it has a style for, the others keep the default palette. The section also holds the **Use layer symbology** and **Apply to layer…** buttons that exchange styles with the QGIS map (see [Sharing symbology with the QGIS map](#sharing-symbology-with-the-qgis-map)). If a plot has bubble sizing enabled, symbol size is controlled by the bubble scale instead and can't be overridden per category.

_A Wilson (1989) TAS diagram with its Style panel (here, the samples outside all TAS fields - `NULL` - are hidden)_
![Plot window and Style panel](plot_window_style_panel.png)

**Making room for the plot:** the panel's title bar has a **collapse/expand arrow** button - collapsing shrinks the panel to a slim strip at the window edge (or to just its title bar when docked at the top/bottom) so the plot gets the space, and expanding restores its previous size. The panel can be docked to any side of the plot window (drag its title, or use the float button to detach it into its own window), and the highlighted **bars** between the plot and the panel, and between the **Categories** and **Legend** sections, can be dragged to change their width/height. The panel scrolls if it is made smaller than its contents. Each section of the panel (**Statistics**, **Style Management**, **Categories**, **Legend**) also has a clickable header that collapses or expands it; **Style Management** starts collapsed, and collapsing one of Categories/Legend gives its space to the other.

### Sharing symbology with the QGIS map

Plots and the map can use the same category colours, marker shapes, sizes and labels. Both directions are opt-in; without them plots keep the plugin's default styling.

**Map → plot: Use layer symbology.** Style the layer in QGIS with a **Categorized** symbology on the same field as the plot's **Category**, then either tick **Use layer symbology** under Layer Selection (applies to the next plot) or click the **Use layer symbology** toggle button in an open plot's Style panel (**Style Management**), which restyles that plot straight away - click it again to return to the default plot styles. The two are kept in sync.
- Each category takes its colour, marker shape, size and label from the map; categories unchecked in the QGIS Layers panel start hidden (untick them in the Style panel to show them).
- Categories missing from the map symbology, and QGIS's "all other values" category, keep the default plot styling.
- Map marker shapes without a plot equivalent (e.g. heart, arrow, SVG or font markers) are drawn as circles; a note is written to the QGIS **Log Messages** panel.
- The option is greyed out, with a tooltip explaining why, when the layer's symbology isn't Categorized or classifies a different field than the plot's Category.
- If the map symbols have a **data-defined size** (e.g. set with the QGIS **Size Assistant**), it fills in the current tab's [Bubble Size](#bubble-size-all-tabs) settings (field, scaling, min/max size). A size set by **Apply to layer…** comes back exactly; a Size Assistant setting is converted to the closest plugin scaling, and the plot scales between the minimum and maximum of the plotted data. From the Style panel button, generate the plot again to apply the bubble sizes.

_The map (left) and the plot (right) share the same categorised symbology, on the TAS classification field_
![Shared symbology](symbology_sync.png)

**Plot → map: Apply to layer….** In the Style panel's **Style Management** section, **Apply to layer…** replaces the layer's symbology, after confirmation, with a Categorized symbology on the plot's Category field that matches the plot: colour, marker shape, size, fill, transparency, labels and which categories are shown. Values not in the plot go to a grey "all other values" category so no features disappear from the map. If the plot uses bubble sizing, the map symbols get a matching data-defined size (same field, unit conversion, scaling and size range). The layer's previous style is saved first (named "Before plot style export …"), so you can switch back to it from **Layer Properties > Symbology > Style**.

### Category statistics overlay (mean ± 2σ, median, IQR)

The Style panel's **Statistics** section adds three independent checkboxes to any generated plot. When any of them is ticked, each visible category's individual points/lines are faded into the background and the chosen statistics are drawn on top:
- **Show mean ± 2σ**: a mean marker (or, for Spider diagrams, a mean trace) with 2-standard-deviation error bars
- **Show median**: an open ring around the category's symbol (a dashed trace with open markers on Spider diagrams)
- **Show interquartile range (IQR)**: an unfilled box from the 25th to the 75th percentile on both axes (a shaded band on Spider diagrams)

Spider diagram statistics are computed in log10 space. Untick **Show faded individual data** (ticked by default) to hide the faint points/lines and show the statistics alone. An **Individual data as envelope** checkbox swaps the faded points/lines for a plain, contour-less semi-transparent envelope (a convex hull for scatter-type plots, a min/max band for Spider diagrams) instead. **Background opacity** and **Line thickness** spinboxes control the faded/envelope opacity and the statistics' line weight. The mean and median markers follow the plot's bubble-size scaling when active, and all the statistics stay in sync with a category's colour and marker if you edit them afterwards.

_Spider diagrams of granites, granodiorites and diorites: mean ± 2σ over the faded samples (left), interquartile range bands (centre), and mean ± 2σ over min/max envelopes (right)_
![Statistics overlays](stats_overlay.png)

### Bubble Size (all tabs)

Every tab has an optional **Bubble Size** section: pick a numeric field to scale symbol size by (**Size by** is a tick list: tick several entries to size by their sum, with the same unit handling and warnings as described in [Adding fields together](#adding-fields-together-custom-xy-custom-ternary-and-bubble-size); on the Spider, Discrimination and Minerals tabs it also lists the layer's own numeric fields after the built-in elements/oxides), choose a scaling method (**Linear**, **Log10** or **Exponential**), and set the minimum/maximum symbol size. The data range mapped to those sizes is computed automatically from the selected samples (shown in the panel) and a small reference-size legend is drawn on the plot. On the Spider tab, bubble sizing scales each sample's line markers instead of a scatter point. Bubble sizing can be exported to, or read from, a data-defined symbol size on the QGIS layer - see [Sharing symbology with the QGIS map](#sharing-symbology-with-the-qgis-map).

_Fe₂O₃T vs MgO, with bubbles scaled by SiO₂ (linear scaling) and the reference-size legend_
![Bubble plot](bubble_plot.png)

### Colour by value (all tabs)

To colour the samples by a numeric attribute (e.g. Au, an age or a ratio stored in the layer) instead of by category, pick the field in **Colour by** under Layer Selection. It applies to every plot type, with or without a **Category**. Choose the **Colour ramp**: a Matplotlib selection, the 40 Scientific Colour Maps 8 of Fabio Crameri (`batlow`, `roma`, `vik`, ...), FreezeWarm and plasma (20 classes), with a preview of each, default `viridis`. Tick **Reverse** to flip it, or **Log** for a logarithmic scale, on which values ≤ 0 are grey.

- Each sample's symbol (on the Spider tab, its line and markers) takes the colour of its value, and a colour bar labelled with the field (or its alias) is added to the plot. Samples without a value are grey.
- Negative values follow the Custom XY tab's below-detection-limit substitution when it is turned on.
- Categories keep their marker shape, size, fill, transparency, visibility and statistics overlays. Their legend swatches turn grey, since colour now shows the value. Colour edits in the Style panel then only apply to the statistics overlays.
- Bubble Size can be combined with it, so one field sets the size and another the colour.

### Adding fields together (Custom XY, Custom Ternary and Bubble Size)

The Numerator and Denominator lists of Custom XY and Custom Ternary, and the **Size by** list of every tab's Bubble Size section, are tick lists: tick several entries to add them together, e.g. **Na2O + K2O** for a total-alkali axis, `(Na2O + K2O) / Al2O3` with Al2O3 as the denominator, or symbols sized by Na2O + K2O. Entries are added in the order you tick them, and the sum is shown in the list and in the axis/apex label or bubble-size legend. `1 (none)` can't be combined with other entries. The lists open wide enough to show every entry in full.

The **⋮** button next to each Num and Denom list has a **Clear** option to untick everything, and **Save ticked entries as…** to give the current entries a name (e.g. *Alkalis* for Na2O + K2O). Saved selections then appear in the **⋮** menu of every Num and Denom list, on both tabs, and are kept in your QGIS user settings, so they stay available in other projects. Entries the current list doesn't offer (e.g. layer fields missing from this layer) are left unticked, with a warning in the message bar.

Units are made consistent before adding:
- Built-in oxides are added in wt%, built-in elements in ppm; a mix of oxides and elements is converted to ppm.
- With **Show all numeric fields**, layer fields are used as stored; only a ppm/ppb/wt% suffix in a field name (e.g. `Rb_ppm`, `Ba_ppb`, `Na2O_pct`) lets the plugin convert them to a common unit.
- If the units of the ticked entries can't be reconciled (unknown units, Mg#, or REE-normalised values mixed with others), a warning lists them before plotting and lets you cancel. **Make sure fields added together are concentrations reported in the same unit.**

A sample is only plotted if every ticked entry has a value.

### Below-detection-limit values (Custom XY only)

Exploration datasets often code values below detection as negative numbers (e.g. `-5` meaning "below detection limit of 5"). By default these plot as literal negative values instead of being silently dropped. The Custom XY tab's **Data Preprocessing** sub-tab can instead substitute them with a positive proxy:
- Half of detection limit
- Detection limit
- Random value (0 to detection limit)
- Fixed value (e.g. `0.001`)

Substitution is computed per-row from each value's own encoded detection limit, so datasets with multiple detection limits per element (e.g. 1-200 ppm depending on analytical method) aren't degraded by a single global substitution. **Review Negative Values in Selected Fields** summarises how many negative values and what detection-limit range exist for the currently chosen X/Y fields, and plots a histogram, to help pick an appropriate substitution before enabling it.

### Interactive point/line selection

**Scatter-based plots** (Discrimination/Classification, Custom XY, Custom Ternary, Minerals, Petrophysics):

| Action | Result |
|---|---|
| Left-click a point | Select that feature in QGIS (replaces current selection) |
| Shift + left-click a point | Add or remove that feature from the QGIS selection |
| Left-click empty space | Clear the QGIS selection |
| Left-click drag | Select all points enclosed by the drawn area (freehand or rectangle) |
| Shift + left-click drag | Add all points enclosed by the area to the current selection (union) |
| Esc | Clear the QGIS selection |

**Spider diagrams:**

| Action | Result |
|---|---|
| Click a sample line | Select that feature in QGIS (replaces current selection) |
| Shift + click a sample line | Add or remove that feature from the QGIS selection |
| Left-click drag | Select every sample with a data point inside the drawn area (freehand or rectangle) |
| Shift + left-click drag | Add those samples to the current selection (union) |
| Esc | Clear the QGIS selection |

The Style panel's **Selection** section sets the drawing **Tool** (**Freehand** or **Rectangle**; new plots keep your last choice) and has a **Clear selection** button. Tick **Add to selection** to combine several zones of interest without holding Shift: each new area or clicked sample then adds to the selection.

Selected features are highlighted on the map using QGIS's standard selection colour, and rendered on top of other features in the layer: as soon as a layer is chosen in the plugin, its **Control feature rendering order** is set to `is_selected()` ascending, and set again whenever the layer's symbology is changed (including by **Apply to layer…**). Any rendering order you had already defined is kept as a secondary sort.

Selection also works in the other direction: features you select on the QGIS map (Select Features tools, attribute table, etc.) are highlighted on every plot that is open for that layer, so you can, for example, select a lava flow or area on the map and see where it falls on a TAS or discrimination diagram. On scatter-type plots, selected points (red outline) are drawn above all unselected points, so they stay visible in densely clustered data; on Spider diagrams, selected sample lines are drawn bold and on top while the others are dimmed. Hovering near a point/line shows a popup tooltip using the **Add label** field. Points and lines of categories hidden in the Style panel can't be hovered, clicked or area-selected.

> **Note:** Selection is only active when the matplotlib toolbar is in its default state. If zoom or pan is active, click the home/arrow button in the toolbar first to deactivate it.

_The most Na₂O-rich granites, selected on a Na₂O-MgO-Fe₂O₃T ternary and labelled with their SAMPLEID, are selected on the map at the same time_
![Plot Selection](plot2map.png)

### Assign labels to points

The **Add label** dropdown and checkbox (Layer Selection) permanently labels selected points/lines in a plot using the chosen field, and also defines the hover popup label. Labels are drawn with a semi-transparent white background and always on top of plotted points, for readability.

### Recall, save and copy selections

Every selection made on the map or on a plot while the plugin is open is added to the **Selections** list in the Samples section. Pick an entry, or use the **◀** and **▶** buttons, to select those samples again on the map, the plots and the Samples list.

**Save…** gives the current selection a name and notes (shown as a tooltip in the list), handy for keeping track of different tests. Saved selections are marked ★ and stored with the layer in the QGIS project (save the project to keep them); the others last until QGIS closes, and the 30 most recent are kept. **Delete** removes the listed entry, without changing what is selected.

**Copy Table** copies the attribute table of the samples selected in the Samples list to the clipboard, tab-separated so it pastes straight into a spreadsheet. **Copy Labels** copies the values of the **Add label** field for those samples as an expression, e.g. `"Sample" IN ('TAR4-S001', 'TAR4-S005', 'TAR4-S011')`, ready to paste into a layer filter or a Select by Expression, or below a figure to list the samples it highlights.

### Filter layer to selection

In the **Samples** section, **Filter Layer to Selected** turns whatever is currently selected in QGIS (e.g. after lasso/rectangle-selecting points on a plot) into a real layer filter, so the sample list, plots and attribute table only see those features - handy for saving a selection without editing the source data. If the layer already had a filter, it is remembered: **Clear Filter** removes the plugin's filter and gives that previous filter back (after confirmation), rather than removing every filter. A filter that was not set by **Filter Layer to Selected** is only removed after a warning showing it, as it can't be recovered afterwards - to plot all the samples a filter lets through, click **All** instead.

### Assign classification fields to the layer

For Discrimination/Classification and Minerals plots, **Add Classification Field to Layer** (Samples panel) writes a new/updated text field to the layer, containing the field name each feature falls into for the currently selected diagram (or `void` if outside all defined fields).

### REE shape coefficients (λ0-λ4)

On the Spider tab, **Add λ0-λ4 to Layer (selected samples)** (in the **REE Shape Coefficients** section) fits the chondrite-normalised REE pattern of each sample selected in the Samples list to the orthogonal polynomials of O'Neill (2016), and writes the shape coefficients to the numeric layer fields `lambda0` to `lambda4` (created if needed; other features are left unchanged):

ln([REE]/[REE]CI) = λ0 + λ1·f1 + λ2·f2 + λ3·f3 + λ4·f4

- **λ0**: average of ln([REE]/[REE]CI) (overall REE enrichment)
- **λ1**: linear slope (positive for LREE-enriched patterns)
- **λ2**: quadratic curvature
- **λ3**: sigmoidal deviation (inflections at the ends of the pattern)
- **λ4**: W/M-shaped term

The calculation uses only the paper's reference data - CI chondrite abundances and REE³⁺ ionic radii in eight-fold coordination (Shannon, 1976) from its Table 1, and the orthogonal polynomials f1-f4 from its Table 2 - whatever normalisation is chosen for the spider diagram. Eu is never used in the fit (Eu anomalies), and the same polynomials are used whatever REE are missing, so the coefficients stay comparable between samples. A sample needs at least 6 REE with positive values (Eu excluded), including one of La-Nd and one of Er-Lu; otherwise its fields are left empty and the reason is given in the summary message. REE fields are found and converted to ppm as for the plots, and the fields used are listed in the QGIS **Log Messages** panel.

λ0, λ1 and λ2 capture nearly all the information of common REE patterns; λ3 and λ4 are only significant with very precise analyses (about 2% or better). The classic **λ2 vs λ1** diagram can be drawn on the Custom XY tab with **Show all numeric fields** ticked.

O'Neill, H. St. C. (2016). The Smoothness and Shapes of Chondrite-normalized Rare Earth Element Patterns in Basalts. *Journal of Petrology* 57, 1463-1508. [doi:10.1093/petrology/egw047](https://doi.org/10.1093/petrology/egw047). The same method is implemented in [pyrolite](https://pyrolite.readthedocs.io/en/main/examples/geochem/lambdas.html).

## Data Requirements

Your layer should have fields containing geochemical data. The plugin automatically finds fields matching common naming conventions:
- Plain element/oxide names: `La`, `Ce`, `Nb`, `Zr`, `TiO2`, `K2O`, etc.
- With unit suffixes: `La_ppm`, `Zr_PPM`, `Nb (ppm)`, `TiO2_pct`, `K2O_wt`, etc.
- `Symbol_Fullname` style: `Na_Sodium`, `K_Potassium`, `Cl_Chlorine`, etc. (the suffix must be the element's name, so e.g. a `Y_UTM` coordinate field is never taken as yttrium)
- Isotope-labelled element fields: `Sr88`, `Y89`, `La139`, `88Sr`, `Sr_88`, `Sr88_ppm`, etc. (if several isotopes of one element are present, the most abundant is used)
- Normalised, ratio, anomaly, error and detection-limit fields (names containing e.g. `Norm`, `Chondrite`, `Ratio`, `_N`, `_2SE`, `_LOD`, or a second element symbol such as `Sr_Y`, `Sr/Y`, `Sm_Nd`, `Eu_Eu*`) are never treated as raw concentrations, so you can keep chondrite-normalised and ratio columns next to the raw data
- Each time a plot is generated, the fields actually used for each element/oxide are listed in the QGIS **Log Messages** panel (**Geochemistry Plotting Tools** tab), e.g. `Sr ← Sr88, Y ← Y89`, so you can check which columns were picked up
- Units (ppm, ppb, wt%) and elemental/oxide forms are auto-detected per field and converted as needed for each plot (e.g. a layer with only `TiO2_pct` can still drive a Ti-in-ppm plot, and vice versa)
- Negative values coded as below-detection-limit are supported in Custom XY plots - see [Below-detection-limit values](#below-detection-limit-values-custom-xy-only)

## Author

Mark Jessell, Julien Perret - Centre of Exploration Targeting, School of Earth and Oceans, University of Western Australia    
Claude AI    

## License

This plugin is free software; you can redistribute it and/or modify it under the terms of the MIT license.

The bundled **Scientific Colour Maps 8** (used by **Colour by**) are © 2023 Fabio Crameri, MIT licence (see `LICENCE_ScientificColourMaps.txt`): *Crameri, F., 2023. Scientific colour maps (version 8). Zenodo. [https://doi.org/10.5281/zenodo.1243862](https://doi.org/10.5281/zenodo.1243862).*

## Example Plots
![Example Plots](Montage.png) 

## Alternatives
- **ioGAS** way more complete commercial system https://www.imdex.com/software/iogas
- **Geoplotters** way more complete Open Source excel templates https://www.geoplotters.com/
- **GeoChemical Data toolkit (GCDkit)** way more complete Open Source R program https://www.gcdkit.org/
- **igrock tools** way more complete online tool https://www.science.smith.edu/~jbrady/petrology/igrocks-tools/igtools-list.php

## Logo
Thanks to https://pixabay.com/vectors/bottles-blue-green-transparent-34333/

## Acknowledgements
Thanks to Quentin Masurel, Leigh Bettenay and Simon Passey for suggestions and beta-testing.
