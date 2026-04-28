import { AbsoluteFill, useCurrentFrame, interpolate } from "remotion";
import React from "react";

export const CameraMovement: React.FC<{
  type: string;
  durationInFrames: number;
  children: React.ReactNode;
}> = ({ type, durationInFrames, children }) => {
  const frame = useCurrentFrame();
  const progress = frame / Math.max(durationInFrames, 1);

  let transform = "";
  let filter = "";

  switch (type) {
    case "slow_zoom_dread":
      const zoom = interpolate(progress, [0, 1], [1, 1.15], { extrapolateRight: "clamp" });
      transform = `scale(${zoom})`;
      break;

    case "closeup_tension":
      const zoomClose = interpolate(progress, [0, 1], [1.1, 1.25], { extrapolateRight: "clamp" });
      transform = `scale(${zoomClose})`;
      break;

    case "shaky_chaos":
      const shakeX = Math.sin(frame * 0.7) * 4 + Math.sin(frame * 1.3) * 2;
      const shakeY = Math.cos(frame * 0.9) * 3 + Math.cos(frame * 1.1) * 2;
      const shakeRot = Math.sin(frame * 0.5) * 0.5;
      transform = `translate(${shakeX}px, ${shakeY}px) rotate(${shakeRot}deg)`;
      break;

    case "dutch_angle_unease":
      const angle = interpolate(progress, [0, 0.3, 0.7, 1], [0, 2, 2, 0], { extrapolateRight: "clamp" });
      const driftX = Math.sin(frame * 0.02) * 10;
      transform = `rotate(${angle}deg) translateX(${driftX}px) scale(1.05)`;
      break;

    case "pull_back_reveal":
      const pullZoom = interpolate(progress, [0, 1], [1.3, 1], { extrapolateRight: "clamp" });
      transform = `scale(${pullZoom})`;
      break;

    case "overhead_surveillance":
      const panX = interpolate(progress, [0, 1], [-20, 20], { extrapolateRight: "clamp" });
      transform = `translateX(${panX}px) scale(1.05)`;
      filter = "brightness(0.9) contrast(1.1)";
      break;

    case "tracking_follow":
      const trackX = interpolate(progress, [0, 0.5, 1], [-30, 0, 30], { extrapolateRight: "clamp" });
      transform = `translateX(${trackX}px)`;
      break;

    case "low_angle_power":
      const lowZoom = interpolate(progress, [0, 1], [1.05, 1.12], { extrapolateRight: "clamp" });
      transform = `scale(${lowZoom}) translateY(20px)`;
      break;

    case "high_angle_vulnerability":
      const highZoom = interpolate(progress, [0, 1], [1.1, 1.05], { extrapolateRight: "clamp" });
      transform = `scale(${highZoom}) translateY(-15px)`;
      break;

    case "wide_establishing":
    default:
      const breathe = Math.sin(frame * 0.015) * 3;
      transform = `translateY(${breathe}px)`;
      break;
  }

  return (
    <AbsoluteFill
      style={{
        transform,
        filter: filter || undefined,
        transformOrigin: "center center",
      }}
    >
      {children}
    </AbsoluteFill>
  );
};
