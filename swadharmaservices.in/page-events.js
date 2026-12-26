/* page-events.js — coming events across the network.
   Events live on the new platform (swadharma_2026), not on the API that
   SW.api talks to, so this page has its own address for it. The feed carries
   only what a trust has published, and only trusts that chose to be listed.
   Each card opens the event's own page on that trust's site. */
(function () {
    "use strict";

    var FEED = "https://swadharma2026-api-332912113546.asia-south1.run.app/api/v1/public/network/events";
    var node = SW.el("evList");
    if (!node) return;

    /* A date is a calendar day: written in UTC so that no time zone moves it. */
    function day(ymd) {
        return new Intl.DateTimeFormat("en-IN", { day: "numeric", month: "long", year: "numeric", timeZone: "UTC" })
            .format(new Date(ymd + "T00:00:00Z"));
    }
    function dates(e) {
        return e.starts_on === e.ends_on ? day(e.starts_on) : day(e.starts_on) + " – " + day(e.ends_on);
    }
    function https(url) { return /^https:\/\//.test(url || "") ? url : ""; }

    function card(e) {
        return '<article class="dir-card">' +
            "<h2 class=\"ev-name\">" + SW.esc(e.name) + "</h2>" +
            '<span class="dir-where">' + SW.esc(dates(e)) + "</span>" +
            (e.tagline ? '<p class="dir-note">' + SW.esc(e.tagline) + "</p>" : "") +
            '<div class="dir-meta"><span>' + SW.esc(e.organisation) + "</span>" +
            (e.venue ? "<span>" + SW.esc(e.venue) + "</span>" : "") + "</div>" +
            (https(e.url) ? '<div class="dir-act"><a class="dir-link" href="' + SW.esc(e.url) + '" aria-label="' + SW.esc("Details of " + e.name) + '">Details →</a></div>' : "") +
            "</article>";
    }

    fetch(FEED, { headers: { Accept: "application/json" } }).then(function (r) {
        if (!r.ok) throw new Error("HTTP " + r.status);
        return r.json();
    }).then(function (body) {
        var events = body.data.events;
        node.innerHTML = events.length
            ? '<div class="dir-grid">' + events.map(card).join("") + "</div>"
            : '<div class="dir-state"><b>No events announced yet</b>Events appear here when a temple or trust announces them.</div>';
    }).catch(function () {
        node.innerHTML = '<div class="dir-state">Events are unavailable just now. Please try again later.</div>';
    });
})();
