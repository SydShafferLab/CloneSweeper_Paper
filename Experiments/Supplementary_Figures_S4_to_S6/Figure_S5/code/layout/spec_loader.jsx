// Shared reader for paper_figure_spec.json.
//
// Include it from a build script and hand it that script's own location:
//
//   #include "../Paper_Figure_Template/spec_loader.jsx"
//   var SPEC = loadPaperSpec($.fileName);
//
// $.fileName is passed in rather than read here because #include is a
// preprocessor directive: the text is inlined into the caller, so inside this
// file $.fileName would report the caller anyway. Passing it keeps that explicit.

function loadPaperSpec(callerFileName) {
  var here = File(callerFileName).parent;
  var candidates = [
    here.fsName + '/paper_figure_spec.json',
    here.parent.fsName + '/Paper_Figure_Template/paper_figure_spec.json'
  ];

  for (var i = 0; i < candidates.length; i++) {
    var f = File(candidates[i]);
    if (!f.exists) continue;
    f.encoding = 'UTF-8';
    f.open('r');
    var txt = f.read();
    f.close();
    //ExtendScript has no JSON parser. The spec is our own file inside this
    //project, not anything fetched from elsewhere.
    var spec = eval('(' + txt + ')');
    spec._path = f.fsName;
    return spec;
  }

  throw new Error('Cannot find paper_figure_spec.json. Looked in:\n  ' +
                  candidates.join('\n  '));
}

// Resolve the three fonts the spec names, so a missing weight fails here with a
// clear message instead of part way through a build.
function loadPaperFonts(spec) {
  function get(name) {
    try {
      return app.textFonts.getByName(name);
    } catch (e) {
      throw new Error('Font not available: ' + name);
    }
  }
  return {
    light: get(spec.type.body.font),
    lightItalic: get(spec.type.body_italic.font),
    bold: get(spec.type.panel_letter.font)
  };
}
