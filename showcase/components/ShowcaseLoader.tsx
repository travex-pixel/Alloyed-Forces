"use client";
import dynamic from "next/dynamic";
const Showcase = dynamic(() => import("./Showcase"), { ssr: false, loading: () => <div className="boot"><span>Alloyed Forces</span></div> });
export default function ShowcaseLoader() { return <Showcase />; }
