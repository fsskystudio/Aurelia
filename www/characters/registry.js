/* =====================================================================
   Aurelia — Official Character Roster registry
   ---------------------------------------------------------------------
   This file only provides the registration API and the roster array.
   Character cards are DATA ONLY (no app logic) and live in their own
   files next to this one, e.g.:

       www/characters/lili.js
       www/characters/coming-soon.js

   To add a new official character:
     1. Create www/characters/<id>.js and call AureliaCharacters.register({...})
     2. Add one <script src="characters/<id>.js"></script> line in
        www/index.html (before the main app script).
   Future: the same list can be populated from a remote characters.json
   by calling AureliaCharacters.register() with each normalized card.
   ===================================================================== */
(function () {
  'use strict';
  var list = [];
  window.AURELIA_OFFICIAL_CHARACTERS = list;
  window.AureliaCharacters = {
    register: function (card) {
      if (!card || typeof card !== 'object' || !card.id) return null;
      list.push(card);
      return card;
    },
    list: function () { return list.slice(); }
  };
})();
