'use client'

import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { Sword, MessageSquare, Zap, Eye, EyeOff } from 'lucide-react'
import { cn, animations } from '@/lib/utils'
import { playActionSound, playUISound } from '@/lib/audio'

interface GameSceneProps {
  sessionId?: string
  sceneDescription: string
  currentPlayer: string | null
  selectedPlayer: string | null
  perspectiveConfig?: {
    color: string
    emoji: string
    label: string
    description: string
  }
  onTakeAction: (playerName: string, action: string) => void
  loading: boolean
}

export default function GameScene({
  sessionId,
  sceneDescription,
  currentPlayer,
  selectedPlayer,
  perspectiveConfig,
  onTakeAction,
  loading
}: GameSceneProps) {
  const [action, setAction] = useState('')
  const [isActionAnimating, setIsActionAnimating] = useState(false)
  const [actionParticles, setActionParticles] = useState<string[]>([])
  const [quickActions] = useState([
    "I search the room for hidden doors",
    "I attack the goblin with my sword",
    "I try to open the locked chest",
    "I cast fireball at the enemies",
    "I talk to the guard",
    "I look for clues in the area"
  ])

  // Animation effects based on action type
  const getActionEffects = (actionText: string) => {
    const lowerAction = actionText.toLowerCase()

    if (lowerAction.includes('attack') || lowerAction.includes('fight') || lowerAction.includes('strike')) {
      return { type: 'combat', particles: ['⚔️', '💥', '⚡'], duration: 2000 }
    }
    if (lowerAction.includes('cast') || lowerAction.includes('spell') || lowerAction.includes('magic')) {
      return { type: 'magic', particles: ['🔮', '✨', '💫'], duration: 2500 }
    }
    if (lowerAction.includes('search') || lowerAction.includes('look') || lowerAction.includes('examine')) {
      return { type: 'investigation', particles: ['🔍', '👁️', '💡'], duration: 1500 }
    }
    if (lowerAction.includes('move') || lowerAction.includes('walk') || lowerAction.includes('run')) {
      return { type: 'movement', particles: ['🏃', '💨', '🌪️'], duration: 1200 }
    }
    if (lowerAction.includes('talk') || lowerAction.includes('speak') || lowerAction.includes('say')) {
      return { type: 'social', particles: ['💬', '🗣️', '💭'], duration: 1800 }
    }
    if (lowerAction.includes('open') || lowerAction.includes('unlock') || lowerAction.includes('take')) {
      return { type: 'interaction', particles: ['🔓', '🤲', '✋'], duration: 1600 }
    }

    return { type: 'default', particles: ['✨', '⭐', '🌟'], duration: 1500 }
  }

  const triggerActionAnimation = (actionText: string) => {
    const effects = getActionEffects(actionText)
    setIsActionAnimating(true)
    setActionParticles(effects.particles)

    // Reset animation after duration
    setTimeout(() => {
      setIsActionAnimating(false)
      setActionParticles([])
    }, effects.duration)
  }

  const handleSubmitAction = (e: React.FormEvent) => {
    e.preventDefault()
    if (action.trim() && selectedPlayer && selectedPlayer === currentPlayer) {
      playActionSound(action.trim())
      playUISound('click')
      triggerActionAnimation(action.trim())
      onTakeAction(selectedPlayer, action.trim())
      setAction('')
    }
  }

  const handleQuickAction = (quickAction: string) => {
    if (selectedPlayer && selectedPlayer === currentPlayer) {
      playActionSound(quickAction)
      playUISound('click')
      triggerActionAnimation(quickAction)
      onTakeAction(selectedPlayer, quickAction)
    }
  }

  const canTakeAction = selectedPlayer && selectedPlayer === currentPlayer && !loading

  return (
    <motion.div
      className="bg-background-surface border border-border-primary rounded-lg shadow-xl overflow-hidden relative"
      {...animations.fadeIn}
    >
      {/* Ambient magic effects */}
      <div className="absolute inset-0 gradient-arcane opacity-20 pointer-events-none" />
      <div className="absolute inset-0 magic-shimmer pointer-events-none" />

      {/* Action Animation Overlay */}
      <AnimatePresence>
        {isActionAnimating && (
          <motion.div
            className="absolute inset-0 pointer-events-none z-20"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
          >
            {/* Particle Effects */}
            {actionParticles.map((particle, index) => (
              <motion.div
                key={index}
                className="absolute text-4xl"
                initial={{
                  x: '50%',
                  y: '50%',
                  scale: 0,
                  rotate: 0
                }}
                animate={{
                  x: `${30 + Math.random() * 40}%`,
                  y: `${20 + Math.random() * 60}%`,
                  scale: [0, 1.5, 0],
                  rotate: 360
                }}
                transition={{
                  duration: 2,
                  delay: index * 0.2,
                  ease: "easeOut"
                }}
              >
                {particle}
              </motion.div>
            ))}

            {/* Screen Flash Effect */}
            <motion.div
              className="absolute inset-0 bg-white/10"
              initial={{ opacity: 0 }}
              animate={{ opacity: [0, 0.3, 0] }}
              transition={{ duration: 0.5 }}
            />

            {/* Energy Wave Effect */}
            <motion.div
              className="absolute inset-0 border-4 border-accent-primary/30 rounded-lg"
              initial={{ scale: 0.8, opacity: 0 }}
              animate={{
                scale: [0.8, 1.2, 1.5],
                opacity: [0, 0.6, 0]
              }}
              transition={{ duration: 1.5 }}
            />
          </motion.div>
        )}
      </AnimatePresence>

      {/* Header */}
      <div className="relative z-10 p-6 border-b border-border-primary">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 bg-accent-primary/20 rounded-lg flex items-center justify-center">
              <Sword className="w-5 h-5 text-accent-primary" />
            </div>
            <div>
              <h2 className="text-xl font-semibold text-text-primary flex items-center gap-2">
                📜 Current Scene
                {currentPlayer && (
                  <motion.span
                    className="text-sm bg-accent-secondary/20 text-accent-secondary px-3 py-1 rounded-full border border-accent-secondary/30"
                    initial={{ scale: 0.8, opacity: 0 }}
                    animate={{ scale: 1, opacity: 1 }}
                    key={currentPlayer}
                  >
                    ⚔️ {currentPlayer}'s Turn
                  </motion.span>
                )}
              </h2>
              {perspectiveConfig && (
                <p className="text-text-muted text-sm mt-1">
                  Viewing through {perspectiveConfig.emoji} {perspectiveConfig.label} perspective
                </p>
              )}
            </div>
          </div>

          {/* Turn indicator with pulse */}
          {currentPlayer && selectedPlayer === currentPlayer && (
            <motion.div
              className="flex items-center gap-2 text-accent-secondary"
              animate={{ opacity: [0.4, 0.9, 0.4] }}
              transition={{ duration: 2, repeat: Infinity }}
            >
              <div className="w-3 h-3 bg-accent-secondary rounded-full animate-pulse" />
              <span className="text-sm font-medium">Your Turn</span>
            </motion.div>
          )}
        </div>
      </div>

      {/* Action Progress Indicator */}
      <AnimatePresence>
        {loading && (
          <motion.div
            className="relative z-10 mx-6 mb-4"
            initial={{ opacity: 0, y: -20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -20 }}
          >
            <div className="bg-background-elevated/50 border border-accent-primary/30 rounded-lg p-4">
              <div className="flex items-center gap-4">
                {/* Animated Progress Bar */}
                <div className="flex-1">
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-accent-primary font-semibold text-sm">Action in Progress</span>
                    <motion.span
                      className="text-accent-secondary text-xs"
                      animate={{ opacity: [0.5, 1, 0.5] }}
                      transition={{ duration: 1.5, repeat: Infinity }}
                    >
                      Processing Reality...
                    </motion.span>
                  </div>
                  <div className="w-full bg-background-surface rounded-full h-2 overflow-hidden">
                    <motion.div
                      className="h-full bg-gradient-to-r from-accent-primary to-accent-secondary rounded-full"
                      initial={{ width: "0%" }}
                      animate={{ width: "100%" }}
                      transition={{
                        duration: 8,
                        ease: "easeInOut",
                        repeat: Infinity
                      }}
                    />
                  </div>
                </div>

                {/* Floating Magical Effects */}
                <div className="flex gap-1">
                  {['✨', '💫', '🔮', '⚡'].map((emoji, index) => (
                    <motion.div
                      key={emoji}
                      className="text-lg"
                      animate={{
                        y: [0, -10, 0],
                        opacity: [0.7, 1, 0.7],
                        scale: [1, 1.2, 1]
                      }}
                      transition={{
                        duration: 2,
                        delay: index * 0.3,
                        repeat: Infinity,
                        ease: "easeInOut"
                      }}
                    >
                      {emoji}
                    </motion.div>
                  ))}
                </div>
              </div>

              {/* Anticipation Messages */}
              <motion.div
                className="mt-3 text-center"
                animate={{ opacity: [0.7, 1, 0.7] }}
                transition={{ duration: 2, repeat: Infinity }}
              >
                <span className="text-text-muted text-xs italic">
                  The threads of fate are being woven...
                </span>
              </motion.div>
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Action Input Section */}
      {selectedPlayer && (
        <div className="relative z-10 p-6 border-t border-border-primary">
          <div className="space-y-6">
            {/* Action Status Header */}
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-3">
                <div className={`w-8 h-8 rounded-full flex items-center justify-center ${
                  selectedPlayer === currentPlayer
                    ? 'bg-accent-primary/20 text-accent-primary'
                    : 'bg-text-muted/20 text-text-muted'
                }`}>
                  {selectedPlayer === currentPlayer ? <Zap className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                </div>
                <div>
                  <h3 className="font-semibold text-text-primary">
                    {selectedPlayer === currentPlayer
                      ? `${selectedPlayer}'s Action`
                      : `Viewing as ${selectedPlayer}`
                    }
                  </h3>
                  {selectedPlayer !== currentPlayer && (
                    <p className="text-text-muted text-sm">
                      Waiting for {currentPlayer}'s turn
                    </p>
                  )}
                </div>
              </div>

              {/* Perspective Badge */}
              {perspectiveConfig && (
                <motion.div
                  className={cn(
                    "px-3 py-1 rounded-full text-sm font-medium border perspective-badge",
                    selectedPlayer === currentPlayer
                      ? "bg-accent-primary/20 text-accent-primary border-accent-primary/50"
                      : "bg-accent-secondary/20 text-accent-secondary border-accent-secondary/50"
                  )}
                  whileHover={{ scale: 1.05 }}
                >
                  {perspectiveConfig.emoji} {perspectiveConfig.label}
                </motion.div>
              )}
            </div>

            {/* Action Input Form */}
            <form onSubmit={handleSubmitAction} className="space-y-4">
              <div className="flex gap-3">
                <div className="flex-1 relative">
                  <input
                    type="text"
                    value={action}
                    onChange={(e) => setAction(e.target.value)}
                    placeholder="Describe your arcane action..."
                    className={cn(
                      "w-full px-4 py-3 bg-background-elevated border rounded-lg text-text-primary placeholder-text-muted",
                      "focus:outline-none focus:ring-2 focus:border-accent-primary transition-all",
                      "font-medium",
                      canTakeAction
                        ? "border-border-secondary focus:ring-accent-primary/50"
                        : "border-border-primary opacity-50 cursor-not-allowed"
                    )}
                    disabled={!canTakeAction}
                  />
                </div>
                <motion.button
                  type="submit"
                  disabled={!canTakeAction || !action.trim() || loading}
                  className={cn(
                    "px-6 py-3 rounded-lg font-semibold transition-all duration-200",
                    "flex items-center gap-2 whitespace-nowrap relative overflow-hidden",
                    canTakeAction && action.trim() && !loading
                      ? "bg-gradient-to-r from-accent-primary to-accent-primary-hover text-text-primary shadow-lg hover:shadow-arcane"
                      : "bg-background-elevated border border-border-secondary text-text-muted cursor-not-allowed"
                  )}
                  whileHover={canTakeAction && action.trim() && !loading ? { scale: 1.02 } : {}}
                  whileTap={canTakeAction && action.trim() && !loading ? { scale: 0.98 } : {}}
                >
                  {/* Animated Background Effect */}
                  {canTakeAction && action.trim() && !loading && (
                    <motion.div
                      className="absolute inset-0 bg-gradient-to-r from-transparent via-white/20 to-transparent"
                      animate={{ x: ['-100%', '100%'] }}
                      transition={{ duration: 2, repeat: Infinity, ease: "easeInOut" }}
                    />
                  )}

                  {loading ? (
                    <>
                      {/* Enhanced Loading Animation */}
                      <div className="relative">
                        <motion.div
                          className="w-4 h-4 border-2 border-text-primary/30 border-t-text-primary rounded-full"
                          animate={{ rotate: 360 }}
                          transition={{ duration: 1, repeat: Infinity, ease: "linear" }}
                        />
                        {/* Pulsing outer ring */}
                        <motion.div
                          className="absolute inset-0 w-4 h-4 border-2 border-accent-primary/50 rounded-full"
                          animate={{
                            scale: [1, 1.3, 1],
                            opacity: [0.5, 0, 0.5]
                          }}
                          transition={{ duration: 1.5, repeat: Infinity }}
                        />
                      </div>
                      <span className="animate-pulse">Weaving Reality...</span>
                    </>
                  ) : (
                    <>
                      <motion.span
                        animate={canTakeAction && action.trim() ? {
                          rotate: [0, -10, 10, 0],
                          scale: [1, 1.1, 1]
                        } : {}}
                        transition={{ duration: 0.5, repeat: canTakeAction && action.trim() ? Infinity : 0, repeatDelay: 2 }}
                      >
                        🪄
                      </motion.span>
                      <span>Cast Action</span>
                    </>
                  )}
                </motion.button>
              </div>
            </form>

            {/* Quick Actions */}
            <div className="space-y-3">
              <h4 className="text-sm font-semibold text-text-secondary flex items-center gap-2">
                <Zap className="w-4 h-4" />
                Quick Incantations
              </h4>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                {quickActions.map((quickAction, index) => (
                  <motion.button
                    key={index}
                    onClick={() => handleQuickAction(quickAction)}
                    disabled={!canTakeAction}
                    className={cn(
                      "text-left px-4 py-3 rounded-lg border transition-all duration-200 text-sm",
                      "bg-background-elevated hover:bg-background-surface",
                      canTakeAction
                        ? "border-border-secondary hover:border-accent-primary/50 hover:text-accent-primary text-text-primary"
                        : "border-border-primary text-text-muted cursor-not-allowed opacity-50"
                    )}
                    whileHover={canTakeAction ? { scale: 1.02, y: -1 } : {}}
                    whileTap={canTakeAction ? { scale: 0.98 } : {}}
                  >
                    {quickAction}
                  </motion.button>
                ))}
              </div>
            </div>
          </div>
        </div>
      )}

      {!selectedPlayer && (
        <div className="relative z-10 p-12 text-center">
          <div className="w-16 h-16 bg-accent-primary/10 rounded-full flex items-center justify-center mx-auto mb-4">
            <Eye className="w-8 h-8 text-accent-primary" />
          </div>
          <h3 className="text-lg font-semibold text-text-primary mb-2">Select Your Perspective</h3>
          <p className="text-text-muted">
            Choose a character to view the world through their eyes and take actions.
          </p>
        </div>
      )}
    </motion.div>
  )
}
