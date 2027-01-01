// Adobe Illustrator ExtendScript (JSX)
// Three-panel figure: A the 19-gene heatmap, B lineage scores, C the holdout test.
//
// Writes Fig_19geneCore_v2.ai. It does NOT touch Fig_19geneCore.ai, which carries edits
// made in Illustrator after the first build, nor the template, which is copied on disk
// by the runner and never opened here.
//
// Every panel arrives from save_ai() at exactly 8 pt with a transparent background, so
// this script only re-faces Helvetica to HelveticaNeue-Light and positions. Nothing is
// rescaled; rescaling after placement is what collided labels in the earlier builds.
//
// Layout: the heatmap full width on top, then the two score panels sharing a row at
// half width each. Band labels inside those two are turned 90 degrees, which is what
// buys the horizontal room for them to sit side by side.
//   A  x 36   52 -> 382   536 wide   the 19-gene heatmap
//   B  x 36  410 -> 540   262 wide   per-lineage scores
//   C  x 314 410 -> 610   262 wide   the holdout test
// Letter band 16 pt above a panel. Ink ends at about 603 of 792.
//
// Letters follow reading order and live only here. Panel FILES are named for their
// content, so a relayout changes this array and nothing else.

#include "../../../Revision_Response/Paper_Figure_Template/spec_loader.jsx"

var ROOT  = '<PROJECT_ROOT>/';
var CORE  = ROOT + 'analysis/signature_19_core/';
var AI    = CORE + 'outputs/illustrator/';
var WORK  = File(AI + 'Fig_19geneCore_v2.ai');
var OUTPDF= File(AI + 'Fig_19geneCore_v2.pdf');
var LOG   = AI + 'build_log_v2.txt';

var SPEC  = loadPaperSpec(ROOT + 'Revision_Response/Paper_Figure_Template/spec_loader.jsx');
var FONTS = loadPaperFonts(SPEC);
var MARGIN = SPEC.margins_pt.left, TOP = SPEC.margins_pt.top;
var BODY   = SPEC.type.body.size_pt, LETTER = SPEC.type.panel_letter.size_pt;
var BAND = 16, GAP = 12;

// explicit placement: x, the letter's top, and the panel's top, all from the top edge
var PANELS = [
  { letter: 'A', file: 'panel_heatmap_with_NT.pdf',  x: 36,  lt: 36,  pt: 52  },
  { letter: 'B', file: 'panel_lineage_scores.pdf',   x: 36,  lt: 394, pt: 410 },
  { letter: 'C', file: 'panel_holdout.pdf',          x: 314, lt: 394, pt: 410 }
];

function L(s) { var f = File(LOG); f.encoding='UTF-8'; f.lineFeed='Unix';
                f.open('a'); f.writeln(s); f.close(); }
function r2(n) { return Math.round(n * 100) / 100; }
var f0 = File(LOG); f0.encoding='UTF-8'; f0.open('w'); f0.write(''); f0.close();

if (!WORK.exists) throw new Error('working copy missing; the runner makes it: ' + WORK.fsName);
for (var i = 0; i < PANELS.length; i++)
  if (!File(AI + PANELS[i].file).exists) throw new Error('panel missing: ' + PANELS[i].file);

var PRIOR_UIL = app.userInteractionLevel;
app.userInteractionLevel = UserInteractionLevel.DONTDISPLAYALERTS;
L('Fig_19geneCore_v2 build');
L('spec: ' + SPEC._path);
L('content width ' + SPEC.content_pt.width + ', margin ' + MARGIN + ', band ' + BAND + ', gap ' + GAP);
L('');

// If this file is already open, app.open hands back THAT document, not the fresh copy
// the runner just wrote, and the build appends to a stale figure. It happened: a rerun
// produced 6 panel letters and 694 text frames instead of 3 and 351. Close it first.
for (var di = app.documents.length - 1; di >= 0; di--) {
  if (app.documents[di].name === WORK.name) {
    L('closing an already-open ' + WORK.name + ' so the fresh copy is what gets opened');
    app.documents[di].close(SaveOptions.DONOTSAVECHANGES);
  }
}
var doc = app.open(WORK);
L('opened ' + WORK.name + '   (template and Fig_19geneCore.ai both untouched)');

function layerNamed(n) {
  try { return doc.layers.getByName(n); }
  catch (e) { throw new Error('layer "' + n + '" missing: is this really the template?'); }
}
var artLayer = layerNamed(SPEC.layers.artwork);
var labLayer = layerNamed(SPEC.layers.labels);

var wasLocked = [];
for (var li = 0; li < doc.layers.length; li++) {
  wasLocked.push([doc.layers[li].name, doc.layers[li].locked]);
  doc.layers[li].locked = false; doc.layers[li].visible = true;
}
doc.activeLayer = artLayer;

function releasePageClips(root, pw, ph, depth) {
  depth = depth || 0; if (depth > 6) return 0;
  var n = 0, kids; try { kids = root.pageItems; } catch (e) { return 0; }
  if (!kids) return 0;
  for (var i = 0; i < kids.length; i++) {
    var it = kids[i], isClipped = false;
    try { isClipped = (it.typename === 'GroupItem' && it.clipped); } catch (e) {}
    if (isClipped) {
      var b = it.geometricBounds, w = b[2] - b[0], h = b[1] - b[3];
      if (w >= 0.95 * pw && h >= 0.95 * ph) {
        for (var k = it.pageItems.length - 1; k >= 0; k--)
          if (it.pageItems[k].clipping) { it.pageItems[k].remove(); n++; break; }
        it.clipped = false;
      }
    }
    if (it.typename === 'GroupItem') n += releasePageClips(it, pw, ph, depth + 1);
  }
  return n;
}
function allTextFrames(root, acc) {
  acc = acc || [];
  var kids; try { kids = root.pageItems; } catch (e) { return acc; }
  for (var i = 0; i < kids.length; i++) {
    var it = kids[i];
    if (it.typename === 'TextFrame') acc.push(it);
    else if (it.typename === 'GroupItem' || it.typename === 'CompoundPathItem')
      allTextFrames(it, acc);
  }
  return acc;
}

var inkBottom = 0;
for (var p = 0; p < PANELS.length; p++) {
  var P = PANELS[p];

  doc.activeLayer = artLayer;
  var placed = artLayer.placedItems.add();
  placed.file = File(AI + P.file);
  placed.embed();
  var grp = artLayer.pageItems[0];
  grp.name = 'Panel ' + P.letter;

  var gb = grp.geometricBounds;
  var rel = releasePageClips(grp, gb[2] - gb[0], gb[1] - gb[3]);

  var frames = allTextFrames(grp), ital = 0, resized = 0;
  for (var i = 0; i < frames.length; i++) {
    var ca = frames[i].textRange.characterAttributes, nm = '';
    try { nm = ca.textFont.name; } catch (e) {}
    var isItal = /Italic|Oblique/i.test(nm);
    ca.textFont = isItal ? FONTS.lightItalic : FONTS.light;
    if (isItal) ital++;
    var sz = 0; try { sz = ca.size; } catch (e) {}
    if (Math.abs(sz - BODY) > 0.01) { ca.size = BODY; resized++; }
  }

  grp.position = [P.x, -P.pt];
  var b = grp.geometricBounds;
  L('Panel ' + P.letter + '  ' + P.file);
  L('   artwork ' + r2(b[2]-b[0]) + ' x ' + r2(b[1]-b[3]) + ' pt, clips released ' + rel +
    ', frames re-faced ' + frames.length + ' (' + ital + ' italic), resized ' + resized);
  L('   placed left ' + r2(b[0]) + ', top ' + r2(-b[1]) + ', bottom ' + r2(-b[3]));
  if (b[2] > MARGIN + SPEC.content_pt.width + 0.5)
    L('   WARNING: right edge ' + r2(b[2]) + ' past the content area at ' +
      (MARGIN + SPEC.content_pt.width));
  if (-b[3] > inkBottom) inkBottom = -b[3];

  doc.activeLayer = labLayer;
  var tf = labLayer.textFrames.add();
  tf.contents = P.letter;
  tf.textRange.characterAttributes.textFont = FONTS.bold;
  tf.textRange.characterAttributes.size = LETTER;
  tf.position = [P.x, -P.lt];
  tf.name = 'Letter ' + P.letter;
}
L('');
L('ink ends ' + r2(inkBottom) + ' pt of ' + SPEC.artboard.height_pt +
  '  (tallest reference figure ' + SPEC.content_pt.max_observed_height + ')');

var all = allTextFrames(doc), tally = {}, off = 0;
for (var i = 0; i < all.length; i++) {
  var ca2 = all[i].textRange.characterAttributes, k = '?';
  try { k = ca2.textFont.name + ' @ ' + r2(ca2.size); } catch (e) {}
  tally[k] = (tally[k] || 0) + 1;
  var okBody   = (/HelveticaNeue-Light/.test(k) && Math.abs(ca2.size - BODY) < 0.01);
  var okLetter = (/HelveticaNeue-Bold/.test(k)  && Math.abs(ca2.size - LETTER) < 0.01);
  if (!okBody && !okLetter) off++;
}
L('type audit, ' + all.length + ' text frames');
for (var k2 in tally) L('  ' + tally[k2] + ' x ' + k2);
L(off ? '  ' + off + ' FRAME(S) OFF SPEC' : '  all frames on spec');

for (var li = 0; li < wasLocked.length; li++) {
  try { doc.layers.getByName(wasLocked[li][0]).locked = wasLocked[li][1]; } catch (e) {}
}
doc.saveAs(WORK);
var o = new PDFSaveOptions(); o.preserveEditability = true;
doc.saveAs(OUTPDF, o);
L(''); L('saved ' + WORK.fsName); L('saved ' + OUTPDF.fsName);
doc.close(SaveOptions.DONOTSAVECHANGES);
L(off ? 'BUILD COMPLETE WITH ' + off + ' OFF-SPEC FRAME(S)' : 'BUILD COMPLETE');
app.userInteractionLevel = PRIOR_UIL;
