"use client"

import { useEffect, useState } from "react"
import { motion, AnimatePresence, useReducedMotion } from "framer-motion"
import Image from "next/image"
import { projects } from "@/data/projects"
import { cn } from "@/lib/utils"

// Order the hero carousel independently of the projects list.
const showcaseOrder = ["quoodo", "alpha-tribe", "sulok", "vignanam"]

const showcase = showcaseOrder
  .map((slug) => projects.find((project) => project.slug === slug))
  .filter((project): project is (typeof projects)[number] => Boolean(project))
  .map((project) => ({
    name: project.name,
    image: project.deviceImage,
    industry: project.industry.split("/")[0].trim(),
  }))

const ease = [0.22, 1, 0.36, 1] as const

export function DeviceShowcase() {
  const [currentIndex, setCurrentIndex] = useState(0)
  const [paused, setPaused] = useState(false)
  const prefersReducedMotion = useReducedMotion()
  const current = showcase[currentIndex]

  useEffect(() => {
    if (prefersReducedMotion || paused) return
    const timer = setInterval(() => {
      setCurrentIndex((prev) => (prev + 1) % showcase.length)
    }, 5000)
    return () => clearInterval(timer)
  }, [prefersReducedMotion, paused])

  return (
    <motion.div
      initial={{ opacity: 0, y: 28 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.75, delay: 0.35, ease }}
      className="relative mx-auto w-full max-w-[280px] sm:max-w-[300px]"
      onMouseEnter={() => setPaused(true)}
      onMouseLeave={() => setPaused(false)}
    >
      <div className="absolute left-1/2 top-[45%] -z-10 h-[85%] w-[120%] -translate-x-1/2 -translate-y-1/2 rounded-full bg-[radial-gradient(circle,color-mix(in_oklab,var(--primary)_22%,transparent),transparent_68%)] blur-2xl" />

      <div className="mb-6 flex items-baseline justify-between gap-4">
        <div className="min-w-0 overflow-hidden">
          <AnimatePresence mode="wait">
            <motion.p
              key={current.name}
              initial={prefersReducedMotion ? false : { opacity: 0, y: 8 }}
              animate={{ opacity: 1, y: 0 }}
              exit={prefersReducedMotion ? undefined : { opacity: 0, y: -6 }}
              transition={{ duration: 0.35, ease }}
              className="truncate font-heading text-xl font-semibold tracking-tight text-foreground"
            >
              {current.name}
            </motion.p>
          </AnimatePresence>
        </div>
        <span className="shrink-0 font-mono text-[10px] tabular-nums tracking-wide text-text-muted">
          {String(currentIndex + 1).padStart(2, "0")}
          <span className="text-foreground/25"> / </span>
          {String(showcase.length).padStart(2, "0")}
        </span>
      </div>

      <div className="relative">
        <div className="relative overflow-hidden rounded-[2.35rem] border border-border-glass bg-background p-[5px] shadow-[0_24px_60px_rgba(16,21,28,0.14)]">
          {/* Matches the 9:19.5 ratio of the source screenshots so their own
              status bars and tab bars are never cropped. */}
          <div className="relative aspect-[923/2000] overflow-hidden rounded-[2rem] bg-surface">
            <AnimatePresence mode="wait">
              <motion.div
                key={currentIndex}
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                exit={{ opacity: 0 }}
                transition={{ duration: 0.45 }}
                className="absolute inset-0"
              >
                <Image
                  src={current.image}
                  alt={current.name}
                  fill
                  className="object-cover"
                  sizes="300px"
                  priority
                />
              </motion.div>
            </AnimatePresence>

            {/* Dynamic Island. iOS screenshots never capture it, so it is drawn
                into the empty centre of the status bar: true 126:37.33 ratio,
                32% of screen width, centred on the status bar row (~3.3% down)
                so it clears the clock on the left and the battery on the right. */}
            <div
              aria-hidden="true"
              className="pointer-events-none absolute left-1/2 z-20 w-[32%] -translate-x-1/2 -translate-y-1/2 rounded-full bg-black"
              style={{ top: "3.3%", aspectRatio: "126 / 37.33" }}
            />
          </div>
        </div>
      </div>

      <div className="mt-5 flex items-center justify-center gap-2">
        {showcase.map((item, index) => (
          <button
            key={item.name}
            type="button"
            aria-label={`Show ${item.name}`}
            onClick={() => setCurrentIndex(index)}
            className={cn(
              "h-1.5 rounded-full transition-all duration-200",
              index === currentIndex
                ? "w-6 bg-primary"
                : "w-1.5 bg-foreground/20 hover:bg-foreground/35"
            )}
          />
        ))}
      </div>
    </motion.div>
  )
}
