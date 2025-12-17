'use client'

import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { Plus, Minus, Users, Sparkles } from 'lucide-react'
import { cn, animations } from '@/lib/utils'

interface CreateGameFormProps {
  onCreateGame: (players: string[]) => void
  loading: boolean
}

export default function CreateGameForm({ onCreateGame, loading }: CreateGameFormProps) {
  const [players, setPlayers] = useState(['Throg', 'Elara'])

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    if (players.length >= 1 && players.every(p => p.trim())) {
      onCreateGame(players)
    }
  }

  const addPlayer = () => {
    setPlayers([...players, `Adventurer ${players.length + 1}`])
  }

  const removePlayer = (index: number) => {
    if (players.length > 1) {
      setPlayers(players.filter((_, i) => i !== index))
    }
  }

  const updatePlayer = (index: number, name: string) => {
    const newPlayers = [...players]
    newPlayers[index] = name
    setPlayers(newPlayers)
  }

  const suggestedNames = [
    { name: 'Throg', emoji: '🛡️', desc: 'Warrior' },
    { name: 'Elara', emoji: '🧝', desc: 'Elf Mage' },
    { name: 'Finn', emoji: '🦊', desc: 'Rogue' },
    { name: 'Mira', emoji: '🧙', desc: 'Cleric' },
    { name: 'Drake', emoji: '🐉', desc: 'Barbarian' }
  ]

  return (
    <motion.form
      onSubmit={handleSubmit}
      className="space-y-6"
      {...animations.fadeIn}
    >
      {/* Header */}
      <div className="flex items-center gap-3">
        <div className="w-10 h-10 bg-accent-primary rounded-full flex items-center justify-center">
          <Users className="w-5 h-5 text-text-primary" />
        </div>
        <div>
          <h3 className="text-lg font-semibold text-text-primary">Configure Adventurers</h3>
          <p className="text-text-secondary text-sm">Choose heroes for your quest</p>
        </div>
      </div>

      {/* Player Inputs */}
      <div className="space-y-3">
        <AnimatePresence>
          {players.map((player, index) => (
            <motion.div
              key={index}
              className="flex gap-2"
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              exit={{ opacity: 0, x: 20 }}
              transition={{ duration: 0.2 }}
            >
              <div className="flex-1 relative">
                <input
                  type="text"
                  value={player}
                  onChange={(e) => updatePlayer(index, e.target.value)}
                  className={cn(
                    "w-full px-4 py-3 bg-background-elevated border border-border-primary rounded-md",
                    "text-text-primary placeholder-text-muted focus:outline-none focus:ring-2",
                    "focus:ring-accent-primary focus:border-accent-primary transition-all duration-200",
                    "disabled:opacity-50 disabled:cursor-not-allowed"
                  )}
                  placeholder={`Adventurer ${index + 1} name`}
                  disabled={loading}
                />
                <div className="absolute right-3 top-1/2 transform -translate-y-1/2">
                  {index === 0 && '🛡️'}
                  {index === 1 && '🧝'}
                  {index === 2 && '🦊'}
                  {index === 3 && '🧙'}
                  {index >= 4 && '⚔️'}
                </div>
              </div>
              {players.length > 1 && (
                <motion.button
                  type="button"
                  onClick={() => removePlayer(index)}
                  className={cn(
                    "px-3 py-3 bg-status-error hover:bg-status-error/80 text-text-primary rounded-md",
                    "transition-all duration-200 hover:scale-105 active:scale-95",
                    "disabled:opacity-50 disabled:cursor-not-allowed"
                  )}
                  disabled={loading}
                  whileHover={{ scale: 1.05 }}
                  whileTap={{ scale: 0.95 }}
                >
                  <Minus className="w-4 h-4" />
                </motion.button>
              )}
            </motion.div>
          ))}
        </AnimatePresence>
      </div>

      {/* Add Player Button */}
      <motion.button
        type="button"
        onClick={addPlayer}
        className={cn(
          "flex items-center gap-2 px-4 py-3 w-full bg-accent-secondary/10 hover:bg-accent-secondary/20",
          "border border-accent-secondary/50 text-accent-secondary rounded-md transition-all duration-200",
          "hover:shadow-mythic disabled:opacity-50 disabled:cursor-not-allowed"
        )}
        disabled={loading || players.length >= 6}
        whileHover={{ scale: 1.02 }}
        whileTap={{ scale: 0.98 }}
      >
        <Plus className="w-4 h-4" />
        Summon Another Adventurer
      </motion.button>

      {/* Suggested Characters */}
      <div className="space-y-2">
        <p className="text-text-secondary text-sm">Suggested heroes:</p>
        <div className="flex flex-wrap gap-2">
          {suggestedNames.slice(0, 5).map((suggestion, index) => (
            <motion.button
              key={suggestion.name}
              type="button"
              onClick={() => {
                const availableIndex = players.findIndex(p => !p.trim() || p.startsWith('Adventurer') || p.startsWith('Player'))
                if (availableIndex >= 0) {
                  updatePlayer(availableIndex, suggestion.name)
                } else if (players.length < 6) {
                  setPlayers([...players, suggestion.name])
                }
              }}
              className={cn(
                "px-3 py-1 bg-background-surface border border-border-secondary rounded-full",
                "text-text-secondary text-xs hover:text-accent-primary hover:border-accent-primary",
                "transition-all duration-200 disabled:opacity-50"
              )}
              disabled={loading}
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
            >
              {suggestion.emoji} {suggestion.name}
            </motion.button>
          ))}
        </div>
      </div>

      {/* Submit Button */}
      <motion.button
        type="submit"
        disabled={loading || players.length === 0 || players.some(p => !p.trim())}
        className={cn(
          "w-full px-6 py-4 bg-gradient-to-r from-accent-primary to-accent-primary-hover",
          "hover:from-accent-primary-hover hover:to-accent-primary",
          "text-text-primary font-semibold rounded-lg transition-all duration-200",
          "border border-accent-primary/50 hover:border-accent-primary",
          "shadow-lg hover:shadow-arcane disabled:opacity-50 disabled:cursor-not-allowed",
          "disabled:shadow-none flex items-center justify-center gap-3"
        )}
        whileHover={{ scale: 1.02 }}
        whileTap={{ scale: 0.98 }}
      >
        {loading ? (
          <>
            <div className="w-5 h-5 border-2 border-text-primary border-t-transparent rounded-full animate-spin" />
            <span className="loading-dots">Summoning Adventure</span>
          </>
        ) : (
          <>
            <Sparkles className="w-5 h-5" />
            Begin the Quest
          </>
        )}
      </motion.button>

      {/* Info Text */}
      <div className="text-center">
        <p className="text-text-muted text-xs">
          Each adventurer becomes an AI agent with unique personality and goals
        </p>
      </div>
    </motion.form>
  )
}
