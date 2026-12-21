/* =====================================================================
   Aurelia Official Character Roster — "即将上线 / Coming Soon" previews
   ---------------------------------------------------------------------
   These cards are locked previews shown in the 角色大厅 (Characters hall).
   They follow the same CharacterCard schema; when a character is ready,
   set status: 'playable' (or move it into its own <id>.js file) and it
   becomes selectable everywhere automatically.
   ===================================================================== */
(function () {
  'use strict';
  if (!window.AureliaCharacters) return;

  window.AureliaCharacters.register({
    id: 'yuki',
    status: 'coming_soon',
    name: '雪见',
    title: '清冷系雪之少女',
    tags: ['高冷御姐', '外冷内热'],
    accentColor: '#5D8BF4',
    avatar: 'assets/embed/character-yuki.svg',
    teaser: '初雪落下的时候，就会搬进 Aurelia。',
    favoriteFoods: ['热茶'],
    dislikedFoods: ['辣椒']
  });

  window.AureliaCharacters.register({
    id: 'xingye',
    status: 'coming_soon',
    name: '星野',
    title: '元气星之少女',
    tags: ['元气活泼', '甜食控'],
    accentColor: '#FF7A66',
    avatar: 'assets/embed/character-xingye.svg',
    teaser: '正在赶来的路上，先把星星灯点亮。',
    favoriteFoods: ['草莓蛋糕'],
    dislikedFoods: ['苦瓜']
  });
})();
