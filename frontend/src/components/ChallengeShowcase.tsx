'use client'

import { motion } from 'framer-motion'
import { cn, animations } from '@/lib/utils'

interface ChallengeShowcaseProps {
  onChallengeClick?: (challengeNumber: string) => void
}

const challenges = [
  {
    number: '1',
    title: 'Long Campaign',
    emoji: '🧠',
    description: 'Extended storytelling with memory management',
    color: 'accent-primary',
    difficulty: 'Advanced'
  },
  {
    number: '2',
    title: 'Secrets & Lies',
    emoji: '🕵️',
    description: 'Perspective filtering and knowledge states',
    color: 'accent-secondary',
    difficulty: 'Expert'
  },
  {
    number: '3',
    title: 'The Ruling',
    emoji: '⚖️',
    description: 'Structured reasoning and challengeable rulings',
    color: 'status-warning',
    difficulty: 'Advanced'
  },
  {
    number: '4',
    title: 'Self-Aware Dungeon',
    emoji: '🔮',
    description: 'Self-reflection and error correction',
    color: 'accent-primary',
    difficulty: 'Master'
  }
]

export default function ChallengeShowcase({ onChallengeClick }: ChallengeShowcaseProps) {
  return (
    <div className="grid grid-cols-2 gap-3">
      {challenges.map((challenge, index) => (
        <motion.div
          key={challenge.number}
          className={cn(
            "bg-background-elevated border border-border-secondary rounded-lg p-3",
            "hover:shadow-cosmic transition-all duration-300 cursor-pointer"
          )}
          {...animations.slideUp}
          transition={{ delay: index * 0.1 }}
          whileHover={{ y: -1 }}
          onClick={() => onChallengeClick?.(challenge.number)}
        >
          <div className="flex items-center gap-3 mb-2">
            <span className="text-2xl">{challenge.emoji}</span>
            <div className="flex-1 min-w-0">
              <div className="flex items-center gap-2 mb-1">
                <span className={cn(
                  "text-xs font-mono px-2 py-0.5 rounded-full",
                  `bg-${challenge.color}/20 text-${challenge.color}`
                )}>
                  C{challenge.number}
                </span>
                <span className={cn(
                  "text-xs px-1.5 py-0.5 rounded",
                  challenge.difficulty === 'Master' ? 'bg-status-error/20 text-status-error' :
                  challenge.difficulty === 'Expert' ? 'bg-accent-primary/20 text-accent-primary' :
                  'bg-accent-secondary/20 text-accent-secondary'
                )}>
                  {challenge.difficulty[0]}
                </span>
              </div>
              <h3 className="text-sm font-semibold text-text-primary leading-tight">
                {challenge.title}
              </h3>
            </div>
          </div>
          <p className="text-text-secondary text-xs leading-relaxed">
            {challenge.description}
          </p>
        </motion.div>
      ))}

    </div>
  )
}
