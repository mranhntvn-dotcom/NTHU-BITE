import { useRef } from 'react';
import { View, type HostInstance } from 'react-native';
import { gsap } from 'gsap';
import { useGSAP } from '@gsap/react';
import type { MotionViewProps } from './MotionView';

gsap.registerPlugin(useGSAP);

/** Scoped timelines revert on interruption, navigation and reduced-motion changes. */
export function MotionView({ children, style, variant = 'reveal', triggerKey, active = true, delay = 0 }: MotionViewProps) {
  const root = useRef<HostInstance & HTMLElement>(null);
  useGSAP(() => {
    if (!active || !root.current) return;
    const node = root.current;
    const media = gsap.matchMedia();
    media.add('(prefers-reduced-motion: no-preference)', () => {
      const timeline = gsap.timeline({ delay, defaults: { ease: 'power3.out', overwrite: 'auto' } });
      if (variant === 'hero') {
        const parts = node.querySelectorAll('[data-testid^="club-hero-"]');
        timeline.from(node, { opacity: 0, y: 14, duration: 0.45 });
        if (parts.length) timeline.from(parts, { opacity: 0, y: 24, duration: 0.65,
          stagger: 0.07, clearProps: 'opacity,transform' }, 0.08);
      } else if (variant === 'dialog') {
        timeline.from(node, { opacity: 0, y: 18, scale: 0.98, duration: 0.26 });
      } else if (variant === 'celebrate') {
        timeline.from(node, { opacity: 0, scale: 0.96, y: 8, duration: 0.42, ease: 'back.out(1.2)' });
      } else {
        timeline.from(node, { opacity: 0, y: variant === 'card' ? 12 : 8, duration: 0.3 });
      }
      const hoverable = variant === 'card' && window.matchMedia('(hover: hover) and (pointer: fine)').matches;
      const enter = () => { gsap.to(node, { y: -3, duration: 0.18, ease: 'power2.out', overwrite: 'auto' }); };
      const leave = () => { gsap.to(node, { y: 0, duration: 0.22, ease: 'power2.out', overwrite: 'auto' }); };
      if (hoverable) { node.addEventListener('pointerenter', enter); node.addEventListener('pointerleave', leave); }
      return () => {
        timeline.kill(); node.removeEventListener('pointerenter', enter); node.removeEventListener('pointerleave', leave);
        gsap.killTweensOf(node);
      };
    });
    return () => media.revert();
  }, { scope: root, dependencies: [active, triggerKey, variant, delay], revertOnUpdate: true });
  return <View ref={root} style={style} testID={'motion-' + variant}>{children}</View>;
}
