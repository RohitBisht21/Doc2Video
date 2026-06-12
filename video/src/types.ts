export type Caption = { text: string; startMs: number; endMs: number };

export type Scene = {
  type: "intro" | "feature" | "outro";
  title: string;
  subtitle?: string;
  tagline?: string;
  bullets?: string[];
  image?: string;
  narration: string;
  audioSrc: string;
  durationInFrames: number;
  captions: Caption[];
};

export type Brand = { name: string; primary: string; accent: string };

export type WalkthroughProps = {
  brand: Brand;
  fps: number;
  musicSrc?: string | null;
  transitionFrames: number;
  scenes: Scene[];
};
