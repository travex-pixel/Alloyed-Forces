/* ALL showcase copy lives here. Edit this file to change the story; no component needs to change.
 *
 * Every factual claim carries a `src` pointing at where it came from. Items marked `todo` are
 * placeholders that need the team's confirmation before the site is shared publicly; while
 * `todo` is set they are hidden from the page or shown in a neutral form.
 */

export type Track = "30s" | "2min" | "5min";

export interface Beat {
  id: string;
  /** Presenter notes: what to say on this beat, in order. */
  say: string[];
  /** Which demo tracks include this beat. */
  tracks: Track[];
}

export interface SceneCopy {
  id: string;
  num: string;
  nav: string;
  kicker: string;
  title: string;
  body?: string;
  beats: Beat[];
}

export const EVENT = {
  name: "Alloy Robotics × OpenAI Physical AI Hackathon",
  place: "Sydney",
  date: "5 December 2026",
  short: "Physical AI Hackathon · Sydney · Dec 2026",
  sponsors: ["Alloy", "Antioch", "OpenAI"],
  src: "Team chat on the day; commit and photo timestamps (5 Dec 2026); hackathon starter repo README",
  todo: "Confirm the exact event name and sponsor list against the official brief.",
};

export const AWARD = {
  text: "",
  src: "",
  todo: "Add the judging outcome or award only if there is one on record. Left blank, nothing is shown.",
};

export const PROJECT = {
  name: "Alloyed Forces",
  headline: ["Understand the machine.", "Anticipate the failure."],
  lede:
    "Photos of a robot, its public CAD and datasheets in. A 3D twin and a map of everything that can go wrong out, checked against the robot in front of you.",
  oneLiner:
    "A robot doctor for the cold-start problem: a new robot starts with a full map of what can break, instead of a blank page.",
  src: "Team description (6 Dec 2026); blakeim2000/alloyed-forces README",
};

export const CHALLENGE = {
  statement:
    "Fleet platforms learn what goes wrong from a robot's history. A newly built robot has none. Every fault has to be discovered the hard way, on the hardware.",
  question: "Can a robot start with experience on day one?",
  src: "Team description of the problem (6 Dec 2026)",
  todo: "Replace or extend with the official challenge wording from the hackathon brief.",
  steps: [
    { k: "1", label: "One desktop arm", sub: "SO-101 follower, 3D-printed, six serial-bus servos" },
    { k: "26", label: "catalogued parts", sub: "printed links, servos, boards, cables, fasteners" },
    { k: "27", label: "ways a part can fail", sub: "plus 9 chains where failures combine" },
    { k: "0", label: "hours of history", sub: "nothing to learn from yet: the cold start" },
  ],
  stepsSrc: "docs/PARTS_CATALOG.md, docs/failure_tree.html (blakeim2000/alloyed-forces)",
};

export const PIPELINE = [
  { id: "sources", label: "Public knowledge", sub: "CAD, URDF, servo datasheet, build guide", src: "docs/PARTS_CATALOG.md" },
  { id: "tree", label: "Failure-mode tree", sub: "27 modes · 9 chains · detection methods", src: "docs/failure_tree.html" },
  { id: "photos", label: "Phone photos", sub: "37 photos of the real arm", src: "inspection_report.json counts" },
  { id: "assess", label: "Parallel assessment", sub: "vision-model agents check every mode", src: "harness/workflow.py" },
  { id: "rank", label: "Ranked findings", sub: "30 findings by severity × time to failure", src: "inspection_report.json" },
  { id: "review", label: "Engineer review", sub: "annotated evidence, recommended fixes", src: "viewer/photo_annotations.json" },
];

export const SIMULATION = {
  title: "Rehearse the fix before touching the robot",
  body:
    "The inspection flagged a possible crack at the gripper. We took that one finding into simulation on Antioch: the moving jaw made 10 mm short on a digital twin of the arm.",
  facts: [
    { k: "Fail", v: "the normal grasp, with the jaw 10 mm short" },
    { k: "36", v: "rollouts searching four parameters of the motion" },
    { k: "37th", v: "rollout, using the fitted parameters, delivers the part" },
    { k: "0", v: "hardware trials" },
  ],
  caveat: "Simulation only. The jaw damage was modelled, not measured.",
  src: "docs/antioch-study/study.json (travex-pixel/Alloyed-Forces)",
};

export const ACHIEVED = {
  built: [
    { title: "A failure map for the SO-101", body: "27 part-level failure modes and 9 system chains, each with how to detect it.", src: "docs/failure_tree.html" },
    { title: "A 3D twin from the official CAD", body: "Every printed part, servo and joint from the open-source URDF, linked to the failure map.", src: "viewer/index.html, viewer/failures.html" },
    { title: "A photo inspection harness", body: "37 phone photos checked against every mode in parallel: 30 ranked findings with annotated evidence.", src: "harness/, viewer/inspection_report.json" },
    { title: "Platform hand-offs", body: "The twin and its failure map pushed to Alloy as one artifact; one finding rehearsed on Antioch.", src: "apps/api/app/integrations/alloy.py; docs/antioch-study" },
  ],
  prototype: [
    "Findings come from vision models reading photos; no engineer has signed them off yet.",
    "The failure tree is engineering judgment built for this arm; no public SO-101 FMEA existed to check it against.",
    "The simulation used the stock arm model with one jaw shortened, not a scan of this arm.",
    "Live servo telemetry was not wired into the findings; sensor readings in the guided demo were illustrative.",
  ],
  next: [
    "Have an engineer review the 30 findings and record which were right.",
    "Connect live servo telemetry so suspected faults can be confirmed or cleared.",
    "Run every simulated finding as a scenario and feed results back to the fleet platform.",
    "Repeat for a second robot model to test how much transfers.",
  ],
  applications: [
    { label: "Industrial automation", body: "Commissioning checks for new cells before first shift." },
    { label: "Asset management", body: "A failure map per asset type, ready before history exists." },
    { label: "Maintenance planning", body: "Ranked by time to failure, so effort goes where it is due first." },
    { label: "Inspection & reliability", body: "Photo walk-rounds turned into structured, evidenced findings." },
    { label: "Engineering assurance", body: "Every finding traceable to a photo, a part and a mechanism." },
  ],
  applicationsNote: "Potential applications of the approach. Not deployments or validated outcomes.",
};

export const TEAM = {
  name: "Alloyed Forces",
  members: [
    { handle: "blakeim2000", name: "", role: "Platform: API, web app, workspaces, Alloy integration, deployment", src: "git history, blakeim2000/alloyed-forces" },
    { handle: "arfintr", name: "", role: "Inspection harness, 3D failure explorer, annotated reports, guided demos", src: "git history, blakeim2000/alloyed-forces" },
    { handle: "one-byte-at-a-time", name: "", role: "Landing page and visual style", src: "git history, feature/landingPage" },
    { handle: "travex-pixel", name: "", role: "Antioch fault injection, simulation study, video and deck", src: "git history, travex-pixel/Alloyed-Forces" },
  ],
  todo: "Add names and confirm roles. Handles come from commit authorship; anyone who contributed without committing is missing.",
  thanks: "Thanks to the hackathon organisers and to Alloy, Antioch and OpenAI.",
  cad: "SO-101 CAD: TheRobotStudio/SO-ARM100, Apache-2.0.",
};

export const SCENES: SceneCopy[] = [
  {
    id: "opening", num: "01", nav: "Opening",
    kicker: EVENT.short, title: PROJECT.headline.join(" "), body: PROJECT.lede,
    beats: [{
      id: "hero", tracks: ["30s", "2min", "5min"],
      say: [
        "This is a real robot arm, the SO-101, built from its open-source CAD.",
        "At the hackathon we asked: can a brand-new robot start with experience instead of a blank page?",
      ],
    }],
  },
  {
    id: "challenge", num: "02", nav: "Challenge",
    kicker: "The challenge", title: "A new robot has no history.", body: CHALLENGE.statement,
    beats: [
      { id: "arm", tracks: ["5min"], say: ["One desktop arm. Six servos, a dozen printed parts, a driver board, cables."] },
      { id: "count", tracks: ["5min"], say: ["Catalogue every part and there are 26 of them, each with its own ways to fail."] },
      { id: "cold", tracks: ["2min", "5min"], say: [
        "Fleet platforms learn from history. A new robot has none, so every fault is found the hard way.",
        "That is the cold-start problem we set out to solve.",
      ] },
    ],
  },
  {
    id: "twin", num: "03", nav: "Digital twin",
    kicker: "The digital twin", title: "Every part, every joint, from the official CAD.",
    body: "Built from the open-source URDF. Select a part to see what it is and how it can fail.",
    beats: [
      { id: "overview", tracks: ["2min", "5min"], say: [
        "This is the arm's digital twin, built from the manufacturer's open CAD and joint definitions.",
        "Drag to turn it. Every part is selectable and linked to the failure map.",
      ] },
      { id: "jaw", tracks: ["5min"], say: ["Take the moving jaw: a printed part, driven by the sixth servo. It matters later."] },
      { id: "explode", tracks: ["5min"], say: ["Pull it apart and you can see how the parts stack along the arm."] },
    ],
  },
  {
    id: "faults", num: "04", nav: "Failure map",
    kicker: "Failure intelligence", title: "Everything that can go wrong, in one view.",
    body: "27 ways a part can fail and 9 ways failures combine, mapped to the parts they affect.",
    beats: [
      { id: "potential", tracks: ["5min"], say: [
        "Before looking at the robot, we built this from public knowledge: every way each part can fail, and how you would detect it.",
        "Nothing here is specific to our arm yet. It is all potential.",
      ] },
      { id: "scan", tracks: ["30s", "2min", "5min"], say: [
        "Then we photographed our arm, 37 phone photos, and had vision models check every one of those failure modes against them.",
        "This is a replay of that run. Red was seen in the photos, amber suspected, grey could not be told.",
      ] },
      { id: "top", tracks: ["2min", "5min"], say: [
        "The top risk was not mechanical at all: an unclipped camera cable rubbing through the upper arm.",
        "It was ranked first because it can fail in the first few minutes of use.",
      ] },
      { id: "crack", tracks: ["5min"], say: ["It also flagged a possible crack line by the gripper horn. Hold that thought."] },
    ],
  },
  {
    id: "workflow", num: "05", nav: "Inspection",
    kicker: "From photos to findings", title: "Evidence an engineer can check.",
    body: "Each finding points at a photo, a part and a mechanism, with a recommended fix and an honest status.",
    beats: [
      { id: "pipeline", tracks: ["5min"], say: ["Public knowledge becomes a failure tree. Photos are checked against it in parallel. Findings come out ranked, with evidence."] },
      { id: "evidence", tracks: ["2min", "5min"], say: [
        "Here is the evidence for the top finding: the model marked exactly where the cable runs unclipped.",
        "Every finding is like this: a box on a photo, a reason, and a fix.",
      ] },
      { id: "crack", tracks: ["5min"], say: ["And the suspected crack at the jaw. Not certain, so it is marked suspected, not confirmed."] },
      { id: "sim", tracks: ["2min", "5min"], say: [
        "Then we took one finding, the possible crack at the gripper, into simulation on Antioch: jaw 10 mm short, normal grasp fails.",
        "36 rollouts later, a fitted grasp delivers the part. Zero hardware trials.",
      ] },
    ],
  },
  {
    id: "achieved", num: "06", nav: "Outcome",
    kicker: "What we achieved", title: "A day-one map of what will break.",
    body: "Built in one hackathon day, end to end, on a real robot.",
    beats: [
      { id: "built", tracks: ["30s", "2min", "5min"], say: [
        "In one day: a failure map for the arm, a 3D twin, a photo inspection harness that produced 30 ranked findings, and a simulated fix.",
        "It is a prototype: the findings still need an engineer's sign-off.",
      ] },
      { id: "next", tracks: ["5min"], say: [
        "The same approach applies anywhere a new asset arrives without history: commissioning, maintenance planning, inspection.",
        "Happy to send you the link.",
      ] },
    ],
  },
];

export const TRACKS: { id: Track; label: string }[] = [
  { id: "30s", label: "30 sec" },
  { id: "2min", label: "2 min" },
  { id: "5min", label: "5 min" },
];
