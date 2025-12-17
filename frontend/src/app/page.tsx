'use client'

import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { useRouter } from 'next/navigation'
import axios from 'axios'
import { X, Plus, Sparkles } from 'lucide-react'
import GameInterface from '@/components/GameInterface'
import CreateGameForm from '@/components/CreateGameForm'
import { colors, animations } from '@/lib/utils'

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

// Available heroes for character selection
const availableHeroes = [
  { name: 'Throg', emoji: '🛡️', description: 'The stalwart warrior' },
  { name: 'Elara', emoji: '🧝', description: 'The wise elf mage' },
  { name: 'Finn', emoji: '🦊', description: 'The cunning rogue' },
  { name: 'Mira', emoji: '🧙', description: 'The powerful sorceress' },
  { name: 'Drake', emoji: '🐉', description: 'The mysterious dragonkin' }
]

export default function Home() {
  const [loading, setLoading] = useState(false)
  const [showCharacterModal, setShowCharacterModal] = useState(false)
  const [showCreateGameModal, setShowCreateGameModal] = useState(false)
  const [selectedHeroes, setSelectedHeroes] = useState<string[]>(['Throg', 'Elara'])
  const router = useRouter()

  const createGame = async (players: string[]) => {
    setLoading(true)
    try {
      const response = await axios.post('http://localhost:8000/api/games', { players })
      // Navigate to the game route
      router.push(`/game/${response.data.session_id}`)
    } catch (error) {
      console.error('Failed to create game:', error)
      alert('Failed to create game. This may take up to 30 seconds for initial setup. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  const handleChallengeClick = (challengeNumber: string) => {
    // Different challenges have different player configurations
    const challengeConfigs: Record<string, string[]> = {
      '1': ['Throg', 'Elara'], // Long Campaign
      '2': ['Throg', 'Elara'], // Secrets & Lies
      '3': ['Throg', 'Elara'], // The Ruling
      '4': ['Throg', 'Elara']  // Self-Aware Dungeon
    }

    const players = challengeConfigs[challengeNumber] || ['Throg', 'Elara']
    createGame(players)
  }

  const toggleHero = (heroName: string) => {
    setSelectedHeroes(prev =>
      prev.includes(heroName)
        ? prev.filter(h => h !== heroName)
        : [...prev, heroName]
    )
  }

  const startCustomGame = () => {
    if (selectedHeroes.length > 0) {
      createGame(selectedHeroes)
      setShowCharacterModal(false)
    }
  }

  const handleCreateGame = (players: string[]) => {
    createGame(players)
    setShowCreateGameModal(false)
  }

  return (
    <div className="min-h-screen bg-background-deep text-text-primary font-sans">
      {/* Ambient background effects */}
      <div className="fixed inset-0 gradient-arcane opacity-30 pointer-events-none" />
      <div className="fixed inset-0 gradient-mythic opacity-20 pointer-events-none" />

        <div className="relative z-10 min-h-screen flex flex-col">
        <div className="flex-1 max-w-4xl mx-auto px-6 py-4 flex flex-col justify-center">
            {/* Header */}
            <motion.div
              className="text-center mb-4"
              {...animations.slideUp}
            >
              <h1 className="text-3xl font-bold mb-2 bg-gradient-to-r from-accent-primary to-accent-secondary bg-clip-text text-transparent">
                Neural Command Center ⚡
              </h1>
              <p className="text-sm text-text-secondary">
                Cyberpunk Control Room for Multi-Agent Simulations
              </p>
            </motion.div>

            {/* Compact Challenge Showcase */}
            <motion.div
              className="mb-6"
              {...animations.fadeIn}
              transition={{ delay: 0.1 }}
            >
              <div className="bg-background-surface border border-border-primary rounded-lg p-4 shadow-lg">
                <div className="flex items-center justify-center gap-2 mb-4">
                  <div className="w-6 h-6 bg-accent-secondary rounded-full flex items-center justify-center text-sm">
                    🧠
                  </div>
                  <h2 className="text-lg font-semibold text-text-primary">Challenge Modes</h2>
                </div>

                <div className="grid grid-cols-2 gap-3 max-w-2xl mx-auto">
                  {challenges.map((challenge, index) => (
                    <motion.div
                      key={challenge.number}
                      className="bg-background-elevated border border-border-secondary rounded-lg p-3 hover:shadow-cosmic transition-all duration-300 cursor-pointer hover:scale-102"
                      {...animations.slideUp}
                      transition={{ delay: 0.1 + index * 0.05 }}
                      whileHover={{ y: -1 }}
                      onClick={() => handleChallengeClick(challenge.number)}
                    >
                      <div className="flex items-center gap-2 mb-2">
                        <span className="text-lg">{challenge.emoji}</span>
                        <div className="flex items-center gap-1">
                          <span className="text-xs font-mono px-2 py-0.5 rounded bg-accent-primary/20 text-accent-primary">
                            C{challenge.number}
                          </span>
                        </div>
                      </div>
                      <h3 className="text-sm font-semibold text-text-primary leading-tight mb-1">
                        {challenge.title}
                      </h3>
                      <p className="text-text-secondary text-xs leading-tight">
                        {challenge.description}
                      </p>
                    </motion.div>
                  ))}
                </div>
              </div>
            </motion.div>

            {/* Game Creation Section */}
            <motion.div
              className="mb-6"
              {...animations.fadeIn}
              transition={{ delay: 0.2 }}
            >
              <div className="bg-background-surface border border-border-primary rounded-lg p-4 shadow-lg">
                <div className="flex items-center gap-2 mb-4">
                  <div className="w-6 h-6 bg-accent-primary rounded-full flex items-center justify-center text-sm">
                    🪄
                  </div>
                  <h3 className="text-sm font-semibold">Start New Game</h3>
                </div>
                <div className="space-y-2">
                  <motion.button
                    onClick={() => setShowCharacterModal(true)}
                    className="w-full px-3 py-2 bg-gradient-to-r from-accent-primary to-accent-primary-hover text-text-primary rounded-lg font-medium transition-all duration-200 flex items-center justify-center gap-2 text-sm"
                    whileHover={{ scale: 1.02 }}
                    whileTap={{ scale: 0.98 }}
                  >
                    <Sparkles className="w-3 h-3" />
                    Configure Adventurers
                  </motion.button>
                  <motion.button
                    onClick={() => setShowCreateGameModal(true)}
                    className="w-full px-3 py-2 bg-background-elevated border border-border-secondary text-text-secondary hover:text-text-primary hover:border-accent-secondary rounded-lg font-medium transition-all duration-200 flex items-center justify-center gap-2 text-sm"
                    whileHover={{ scale: 1.02 }}
                    whileTap={{ scale: 0.98 }}
                  >
                    <Plus className="w-3 h-3" />
                    Advanced Setup
                  </motion.button>
                </div>
              </div>
            </motion.div>

            {/* Key Features */}
            <motion.div
              className="flex justify-center"
              {...animations.fadeIn}
              transition={{ delay: 0.3 }}
            >
              <div className="grid grid-cols-2 md:grid-cols-4 gap-2 max-w-md">
                <div className="bg-background-surface/50 border border-border-primary rounded-lg p-2 text-center hover:bg-background-surface/70 transition-colors">
                  <div className="text-lg mb-1">⚡</div>
                  <div className="text-xs font-medium text-text-primary">AI Agents</div>
                </div>
                <div className="bg-background-surface/50 border border-border-primary rounded-lg p-2 text-center hover:bg-background-surface/70 transition-colors">
                  <div className="text-lg mb-1">📊</div>
                  <div className="text-xs font-medium text-text-primary">Live Logs</div>
                </div>
                <div className="bg-background-surface/50 border border-border-primary rounded-lg p-2 text-center hover:bg-background-surface/70 transition-colors">
                  <div className="text-lg mb-1">🔮</div>
                  <div className="text-xs font-medium text-text-primary">Context Engine</div>
                </div>
                <div className="bg-background-surface/50 border border-border-primary rounded-lg p-2 text-center hover:bg-background-surface/70 transition-colors">
                  <div className="text-lg mb-1">🎮</div>
                  <div className="text-xs font-medium text-text-primary">Real-time Play</div>
                </div>
              </div>
            </motion.div>

            {/* Footer */}
            <motion.div
              className="text-center mt-6 pt-3 border-t border-border-primary/50"
              {...animations.fadeIn}
              transition={{ delay: 0.4 }}
            >
              <p className="text-text-muted text-xs">
                Powered by advanced AI orchestration • Built for immersive storytelling
              </p>
            </motion.div>
          </div>
        </div>

        {/* Character Selection Modal */}
        <AnimatePresence>
          {showCharacterModal && (
            <motion.div
              className="fixed inset-0 z-50 flex items-center justify-center p-4"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
            >
              {/* Backdrop */}
              <motion.div
                className="absolute inset-0 bg-black/60 backdrop-blur-sm"
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                exit={{ opacity: 0 }}
                onClick={() => setShowCharacterModal(false)}
              />

              {/* Modal Content */}
              <motion.div
                className="relative bg-background-surface border border-border-primary rounded-xl shadow-2xl max-w-2xl w-full max-h-[90vh] overflow-hidden"
                initial={{ scale: 0.9, opacity: 0, y: 20 }}
                animate={{ scale: 1, opacity: 1, y: 0 }}
                exit={{ scale: 0.9, opacity: 0, y: 20 }}
                transition={{ type: "spring", damping: 25, stiffness: 300 }}
              >
                {/* Header */}
                <div className="p-6 border-b border-border-primary bg-background-elevated/50">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-3">
                      <div className="w-10 h-10 bg-accent-primary rounded-full flex items-center justify-center">
                        🪄
                      </div>
                      <div>
                        <h2 className="text-xl font-semibold text-text-primary">Configure Adventurers</h2>
                        <p className="text-sm text-text-muted">Choose heroes for your quest</p>
                      </div>
                    </div>
                    <motion.button
                      onClick={() => setShowCharacterModal(false)}
                      className="p-2 hover:bg-background-elevated rounded-lg transition-colors"
                      whileHover={{ scale: 1.1 }}
                      whileTap={{ scale: 0.9 }}
                    >
                      <X className="w-5 h-5 text-text-muted" />
                    </motion.button>
                  </div>
                </div>

                {/* Content */}
                <div className="p-6 max-h-96 overflow-y-auto">
                  {/* Selected Heroes */}
                  <div className="mb-6">
                    <h3 className="text-lg font-semibold text-text-primary mb-4">Selected Adventurers</h3>
                    <div className="grid grid-cols-2 gap-4 mb-6">
                      {selectedHeroes.map((hero, index) => {
                        const heroData = availableHeroes.find(h => h.name === hero)
                        return (
                          <motion.div
                            key={hero}
                            className="bg-accent-primary/10 border border-accent-primary/30 rounded-lg p-4 flex items-center gap-3"
                            initial={{ opacity: 0, x: -20 }}
                            animate={{ opacity: 1, x: 0 }}
                            transition={{ delay: index * 0.1 }}
                          >
                            <span className="text-2xl">{heroData?.emoji}</span>
                            <div>
                              <div className="font-semibold text-accent-primary">{hero}</div>
                              <div className="text-xs text-text-muted">{heroData?.description}</div>
                            </div>
                          </motion.div>
                        )
                      })}
                    </div>
                  </div>

                  {/* Available Heroes */}
                  <div>
                    <h3 className="text-lg font-semibold text-text-primary mb-4">Available Heroes</h3>
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                      {availableHeroes.map((hero, index) => {
                        const isSelected = selectedHeroes.includes(hero.name)
                        return (
                          <motion.button
                            key={hero.name}
                            onClick={() => toggleHero(hero.name)}
                            className={`p-4 rounded-lg border transition-all duration-200 text-left ${
                              isSelected
                                ? 'bg-accent-secondary/20 border-accent-secondary text-accent-secondary'
                                : 'bg-background-elevated border-border-secondary hover:border-accent-primary/50 text-text-secondary hover:text-text-primary'
                            }`}
                            whileHover={{ scale: 1.02 }}
                            whileTap={{ scale: 0.98 }}
                            initial={{ opacity: 0, y: 20 }}
                            animate={{ opacity: 1, y: 0 }}
                            transition={{ delay: index * 0.05 }}
                          >
                            <div className="flex items-center gap-3">
                              <span className="text-2xl">{hero.emoji}</span>
                              <div>
                                <div className="font-semibold">{hero.name}</div>
                                <div className="text-xs opacity-75">{hero.description}</div>
                              </div>
                            </div>
                          </motion.button>
                        )
                      })}
                    </div>
                  </div>
                </div>

                {/* Footer */}
                <div className="p-6 border-t border-border-primary bg-background-elevated/30">
                  <div className="flex items-center justify-between">
                    <div className="text-sm text-text-muted">
                      {selectedHeroes.length} adventurer{selectedHeroes.length !== 1 ? 's' : ''} selected
                    </div>
                    <div className="flex gap-3">
                      <motion.button
                        onClick={() => setShowCharacterModal(false)}
                        className="px-4 py-2 bg-background-elevated border border-border-secondary text-text-secondary hover:text-text-primary rounded-lg transition-colors"
                        whileHover={{ scale: 1.05 }}
                        whileTap={{ scale: 0.95 }}
                      >
                        Cancel
                      </motion.button>
                      <motion.button
                        onClick={startCustomGame}
                        disabled={selectedHeroes.length === 0 || loading}
                        className={`px-6 py-2 rounded-lg font-semibold transition-all duration-200 flex items-center gap-2 ${
                          selectedHeroes.length > 0 && !loading
                            ? 'bg-gradient-to-r from-accent-primary to-accent-primary-hover text-text-primary shadow-lg'
                            : 'bg-background-elevated border border-border-secondary text-text-muted cursor-not-allowed'
                        }`}
                        whileHover={selectedHeroes.length > 0 && !loading ? { scale: 1.05 } : {}}
                        whileTap={selectedHeroes.length > 0 && !loading ? { scale: 0.95 } : {}}
                      >
                        {loading ? (
                          <>
                            <div className="w-4 h-4 border-2 border-text-primary/30 border-t-text-primary rounded-full animate-spin" />
                            Summoning...
                          </>
                        ) : (
                          <>
                            <Sparkles className="w-4 h-4" />
                            Begin the Quest
                          </>
                        )}
                      </motion.button>
                    </div>
                  </div>
                </div>
              </motion.div>
            </motion.div>
          )}
        </AnimatePresence>

        {/* Advanced Game Creation Modal */}
        <AnimatePresence>
          {showCreateGameModal && (
            <motion.div
              className="fixed inset-0 z-50 flex items-center justify-center p-4"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
            >
              {/* Backdrop */}
              <motion.div
                className="absolute inset-0 bg-black/60 backdrop-blur-sm"
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                exit={{ opacity: 0 }}
                onClick={() => setShowCreateGameModal(false)}
              />

              {/* Modal Content */}
              <motion.div
                className="relative bg-background-surface border border-border-primary rounded-xl shadow-2xl max-w-md w-full"
                initial={{ scale: 0.9, opacity: 0, y: 20 }}
                animate={{ scale: 1, opacity: 1, y: 0 }}
                exit={{ scale: 0.9, opacity: 0, y: 20 }}
                transition={{ type: "spring", damping: 25, stiffness: 300 }}
              >
                {/* Header */}
                <div className="p-6 border-b border-border-primary bg-background-elevated/50">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-3">
                      <div className="w-10 h-10 bg-accent-secondary rounded-full flex items-center justify-center">
                        ⚙️
                      </div>
                      <div>
                        <h2 className="text-xl font-semibold text-text-primary">Advanced Game Setup</h2>
                        <p className="text-sm text-text-muted">Custom configuration</p>
                      </div>
                    </div>
                    <motion.button
                      onClick={() => setShowCreateGameModal(false)}
                      className="p-2 hover:bg-background-elevated rounded-lg transition-colors"
                      whileHover={{ scale: 1.1 }}
                      whileTap={{ scale: 0.9 }}
                    >
                      <X className="w-5 h-5 text-text-muted" />
                    </motion.button>
                  </div>
                </div>

                {/* Content */}
                <div className="p-6">
                  <CreateGameForm onCreateGame={handleCreateGame} loading={loading} />
                </div>
              </motion.div>
            </motion.div>
          )}
        </AnimatePresence>
      </div>
    )
}

