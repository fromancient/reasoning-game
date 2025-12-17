'use client'

import { useState, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import axios from 'axios'
import { User, Heart, Shield, Package, Flag, Brain, Target, CheckCircle, AlertTriangle } from 'lucide-react'
import { cn, animations } from '@/lib/utils'

interface PlayerPanelProps {
  sessionId: string
  selectedPlayer: string | null
  perspectiveConfig?: {
    color: string
    emoji: string
    label: string
    description: string
  }
  onChallengeRuling: (challengeDescription: string) => void
}

interface PlayerKnowledge {
  player_name: string
  known_facts: string[]
  fact_count: number
}

export default function PlayerPanel({ sessionId, selectedPlayer, perspectiveConfig, onChallengeRuling }: PlayerPanelProps) {
  const [knowledge, setKnowledge] = useState<PlayerKnowledge | null>(null)
  const [challengeText, setChallengeText] = useState('')
  const [showChallenge, setShowChallenge] = useState(false)

  useEffect(() => {
    if (selectedPlayer) {
      loadPlayerKnowledge()
    }
  }, [selectedPlayer, sessionId])

  const loadPlayerKnowledge = async () => {
    if (!selectedPlayer) return

    try {
      const response = await axios.get(`http://localhost:8000/api/games/${sessionId}/players/${selectedPlayer}/knowledge`)
      setKnowledge(response.data)
    } catch (error) {
      console.error('Failed to load player knowledge:', error)
    }
  }

  const handleChallenge = () => {
    if (challengeText.trim()) {
      onChallengeRuling(challengeText.trim())
      setChallengeText('')
      setShowChallenge(false)
    }
  }

  if (!selectedPlayer) {
    return (
      <motion.div
        className="bg-background-surface border border-border-primary rounded-lg p-8 text-center relative"
        {...animations.fadeIn}
      >
        {/* Ambient magic effect */}
        <div className="absolute inset-0 gradient-mythic opacity-10 rounded-lg" />

        <div className="relative z-10">
          <div className="w-16 h-16 bg-accent-primary/10 rounded-full flex items-center justify-center mx-auto mb-4">
            <User className="w-8 h-8 text-accent-primary" />
          </div>
          <h3 className="text-lg font-semibold text-text-primary mb-2">Character Sheet</h3>
          <p className="text-text-muted">
            Select a player to view their character information and reasoning
          </p>
        </div>
      </motion.div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Character Sheet */}
      <motion.div
        className="bg-background-surface border border-border-primary rounded-lg overflow-hidden relative"
        {...animations.fadeIn}
      >
        {/* Ambient magic effect */}
        <div className="absolute inset-0 gradient-arcane opacity-10 pointer-events-none" />

        <div className="relative z-10 p-6">
          <div className="flex items-center gap-3 mb-6">
            <div className="w-10 h-10 bg-accent-primary/20 rounded-lg flex items-center justify-center">
              <User className="w-5 h-5 text-accent-primary" />
            </div>
            <div>
              <h2 className="text-xl font-semibold text-text-primary flex items-center gap-2">
                🧝 {selectedPlayer}'s Character Sheet
                {perspectiveConfig && (
                  <span className="text-sm text-text-muted">
                    ({perspectiveConfig.description})
                  </span>
                )}
              </h2>
            </div>
          </div>

          <div className="grid grid-cols-1 gap-4">
            <div className="bg-background-elevated border border-border-secondary rounded-lg p-4">
              <div className="flex items-center gap-3">
                <Heart className="w-5 h-5 text-status-error" />
                <div>
                  <span className="text-sm text-text-muted">Health</span>
                  <div className="text-lg font-semibold text-text-primary">20/20 HP</div>
                </div>
              </div>
            </div>

            <div className="bg-background-elevated border border-border-secondary rounded-lg p-4">
              <div className="flex items-center gap-3">
                <Shield className="w-5 h-5 text-accent-secondary" />
                <div>
                  <span className="text-sm text-text-muted">Armor Class</span>
                  <div className="text-lg font-semibold text-text-primary">15 AC</div>
                </div>
              </div>
            </div>

            <div className="bg-background-elevated border border-border-secondary rounded-lg p-4">
              <div className="flex items-center gap-3">
                <Package className="w-5 h-5 text-accent-primary" />
                <div className="flex-1">
                  <span className="text-sm text-text-muted">Inventory</span>
                  <div className="text-sm text-text-primary mt-1">
                    Backpack, Torch, Dagger, Health Potion
                  </div>
                </div>
              </div>
            </div>

            <div className="bg-background-elevated border border-border-secondary rounded-lg p-4">
              <div className="flex items-center gap-3">
                <Flag className="w-5 h-5 text-status-warning" />
                <div className="flex-1">
                  <span className="text-sm text-text-muted">Objectives</span>
                  <div className="text-sm text-text-primary mt-1">
                    Explore the dungeon, Find the hidden treasure, Rescue the captured villagers
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </motion.div>

      {/* GM Reasoning Panel */}
      <motion.div
        className="bg-background-surface border border-border-primary rounded-lg overflow-hidden relative"
        {...animations.fadeIn}
        transition={{ delay: 0.1 }}
      >
        {/* Ambient magic effects */}
        <div className="absolute inset-0 gradient-mythic opacity-10 pointer-events-none" />
        <div className="absolute inset-0 magic-shimmer pointer-events-none" />

        <div className="relative z-10 p-6">
          <div className="flex items-center gap-3 mb-6">
            <div className="w-10 h-10 bg-accent-secondary/20 rounded-lg flex items-center justify-center">
              <Brain className="w-5 h-5 text-accent-secondary" />
            </div>
            <div>
              <h2 className="text-xl font-semibold text-text-primary">🧠 Neural Processing</h2>
              <p className="text-text-muted text-sm">AI decision matrix and quantum reasoning</p>
            </div>
          </div>

          {/* Reasoning Segments */}
          <div className="space-y-4">
            {/* Action Segment */}
            <div className="bg-background-elevated border border-border-secondary rounded-lg p-4">
              <div className="flex items-center gap-3 mb-3">
                <Target className="w-5 h-5 text-accent-primary" />
                <h3 className="font-semibold text-text-primary">🎯 Neural Command</h3>
              </div>
              <div className="font-mono text-sm text-text-secondary bg-background-deep/50 p-3 rounded border border-border-primary">
                <p>Player attempts to search the room for hidden doors and secret compartments.</p>
              </div>
            </div>

            {/* Relevant Facts Segment */}
            <div className="bg-background-elevated border border-border-secondary rounded-lg p-4">
              <div className="flex items-center gap-3 mb-3">
                <Package className="w-5 h-5 text-accent-secondary" />
                <h3 className="font-semibold text-text-primary">📊 Data Matrix</h3>
              </div>
              <div className="space-y-2">
                <div className="font-mono text-sm text-text-secondary bg-background-deep/50 p-2 rounded border-l-2 border-accent-primary">
                  • The room contains a wooden chest in the corner
                </div>
                <div className="font-mono text-sm text-text-secondary bg-background-deep/50 p-2 rounded border-l-2 border-accent-primary">
                  • Dust on the floor suggests recent activity
                </div>
                <div className="font-mono text-sm text-text-secondary bg-background-deep/50 p-2 rounded border-l-2 border-accent-primary">
                  • Torchlight reveals uneven stone walls
                </div>
              </div>
            </div>

            {/* Reasoning Steps Segment */}
            <div className="bg-background-elevated border border-border-secondary rounded-lg p-4">
              <div className="flex items-center gap-3 mb-3">
                <Brain className="w-5 h-5 text-status-warning" />
                <h3 className="font-semibold text-text-primary">⚙️ Algorithm Flow</h3>
              </div>
              <div className="space-y-2">
                <div className="font-mono text-sm text-text-secondary bg-background-deep/50 p-2 rounded border-l-2 border-status-warning">
                  1. Evaluate search proficiency vs. room difficulty
                </div>
                <div className="font-mono text-sm text-text-secondary bg-background-deep/50 p-2 rounded border-l-2 border-status-warning">
                  2. Consider environmental clues and narrative consistency
                </div>
                <div className="font-mono text-sm text-text-secondary bg-background-deep/50 p-2 rounded border-l-2 border-status-warning">
                  3. Determine appropriate success/failure outcomes
                </div>
              </div>
            </div>

            {/* Ruling Segment */}
            <div className="bg-background-elevated border border-border-secondary rounded-lg p-4">
              <div className="flex items-center gap-3 mb-3">
                <CheckCircle className="w-5 h-5 text-accent-secondary" />
                <h3 className="font-semibold text-text-primary">🚀 Execution</h3>
              </div>
              <div className="font-mono text-sm text-text-primary bg-accent-secondary/10 p-3 rounded border border-accent-secondary/30">
                <p>Search successful! Player discovers a hidden door behind a tapestry on the north wall. The door appears to be recently used and leads to a narrow passage.</p>
              </div>
            </div>
          </div>
        </div>
      </motion.div>

      {/* Challenge Ruling Panel */}
      <motion.div
        className="bg-background-surface border border-border-primary rounded-lg overflow-hidden relative"
        {...animations.fadeIn}
        transition={{ delay: 0.2 }}
      >
        {/* Ambient magic effect */}
        <div className="absolute inset-0 gradient-arcane opacity-10 pointer-events-none" />

        <div className="relative z-10 p-6">
          <div className="flex items-center gap-3 mb-4">
            <div className="w-10 h-10 bg-status-warning/20 rounded-lg flex items-center justify-center">
              <AlertTriangle className="w-5 h-5 text-status-warning" />
            </div>
            <div>
              <h3 className="text-lg font-semibold text-text-primary">⚠️ Challenge GM Ruling</h3>
              <span className="text-xs bg-status-warning/20 text-status-warning px-2 py-1 rounded-full">
                Challenge 3: Reasoning Traces
              </span>
            </div>
          </div>

          <AnimatePresence>
            {!showChallenge ? (
              <motion.button
                onClick={() => setShowChallenge(true)}
                className="w-full px-4 py-3 bg-status-warning hover:bg-status-warning/80 text-text-primary rounded-lg font-medium transition-all duration-200 flex items-center justify-center gap-2"
                whileHover={{ scale: 1.02 }}
                whileTap={{ scale: 0.98 }}
              >
                <AlertTriangle className="w-4 h-4" />
                Challenge Last Ruling
              </motion.button>
            ) : (
              <motion.div
                className="space-y-4"
                initial={{ opacity: 0, height: 0 }}
                animate={{ opacity: 1, height: 'auto' }}
                exit={{ opacity: 0, height: 0 }}
              >
                <textarea
                  value={challengeText}
                  onChange={(e) => setChallengeText(e.target.value)}
                  placeholder="Explain why you challenge this ruling..."
                  className="w-full px-4 py-3 bg-background-elevated border border-border-secondary rounded-lg text-text-primary placeholder-text-muted focus:outline-none focus:ring-2 focus:ring-status-warning/50 resize-none"
                  rows={4}
                />
                <div className="flex gap-3">
                  <motion.button
                    onClick={handleChallenge}
                    disabled={!challengeText.trim()}
                    className={cn(
                      "flex-1 px-4 py-2 rounded-lg font-medium transition-all duration-200",
                      challengeText.trim()
                        ? "bg-status-warning hover:bg-status-warning/80 text-text-primary"
                        : "bg-background-elevated border border-border-secondary text-text-muted cursor-not-allowed"
                    )}
                    whileHover={challengeText.trim() ? { scale: 1.02 } : {}}
                    whileTap={challengeText.trim() ? { scale: 0.98 } : {}}
                  >
                    Submit Challenge
                  </motion.button>
                  <motion.button
                    onClick={() => {
                      setShowChallenge(false)
                      setChallengeText('')
                    }}
                    className="px-4 py-2 bg-background-elevated border border-border-secondary text-text-secondary hover:text-text-primary rounded-lg transition-colors"
                    whileHover={{ scale: 1.02 }}
                    whileTap={{ scale: 0.98 }}
                  >
                    Cancel
                  </motion.button>
                </div>
              </motion.div>
            )}
          </AnimatePresence>
        </div>
      </motion.div>
    </div>
  )
}
