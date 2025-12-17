'use client'

import { useState, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import axios from 'axios'
import {
  RefreshCw, Eye, FileText, Zap, Users,
  Settings, Moon, Sun, ChevronDown, Terminal, User
} from 'lucide-react'
import GameScene from './GameScene'
import PlayerPanel from './PlayerPanel'
import LogViewer from './LogViewer'
import ChallengeDemo from './ChallengeDemo'
import { cn, perspectives, animations, getPerspectiveConfig } from '@/lib/utils'
import { playUISound, playAmbientSound } from '@/lib/audio'

interface GameInterfaceProps {
  sessionId: string
  onReset: () => void
}

interface GameState {
  session_id: string
  turn: number
  players: string[]
  current_player: string | null
  scene_description: string
}

export default function GameInterface({ sessionId, onReset }: GameInterfaceProps) {
  const [gameState, setGameState] = useState<GameState | null>(null)
  const [loading, setLoading] = useState(false)
  const [activeTab, setActiveTab] = useState<'game' | 'logs' | 'challenges'>('game')
  const [selectedPlayer, setSelectedPlayer] = useState<string | null>(null)
  const [showPerspectiveDropdown, setShowPerspectiveDropdown] = useState(false)
  const [logRefreshTrigger, setLogRefreshTrigger] = useState(0)
  const [showSidebar, setShowSidebar] = useState(false)

  useEffect(() => {
    loadGameState()
    // Play ambient magic sound when game loads
    playAmbientSound('magic')
  }, [sessionId])

  const [isTransitioning, setIsTransitioning] = useState(false)
  const [transitionMessage, setTransitionMessage] = useState('')
  const [perspectiveTransition, setPerspectiveTransition] = useState<{
    from: string | null
    to: string | null
    active: boolean
  }>({ from: null, to: null, active: false })

  // Debug: monitor gameState changes
  useEffect(() => {
    console.log('GameInterface gameState changed:', gameState)
    if (gameState) {
      console.log('Current player:', gameState.current_player, 'Selected player:', selectedPlayer)
    }
  }, [gameState, selectedPlayer])

  // Handle turn transitions with dramatic effects
  useEffect(() => {
    if (gameState?.current_player && gameState.current_player !== selectedPlayer) {
      setIsTransitioning(true)
      setTransitionMessage(`${gameState.current_player}'s turn begins!`)

      // Auto-switch to current player's perspective after a dramatic pause
      const timer = setTimeout(() => {
        setSelectedPlayer(gameState.current_player)
        setIsTransitioning(false)
        setTransitionMessage('')
      }, 2000)

      return () => clearTimeout(timer)
    }
  }, [gameState?.current_player, selectedPlayer])

  // Handle perspective transitions
  useEffect(() => {
    if (selectedPlayer && selectedPlayer !== perspectiveTransition.to) {
      setPerspectiveTransition({
        from: perspectiveTransition.to,
        to: selectedPlayer,
        active: true
      })

      const timer = setTimeout(() => {
        setPerspectiveTransition(prev => ({ ...prev, active: false }))
      }, 1000)

      return () => clearTimeout(timer)
    }
  }, [selectedPlayer])

  const loadGameState = async (playerName?: string) => {
    try {
      console.log('Loading game state for session:', sessionId, 'player:', playerName)
      const response = await axios.get(`http://localhost:8000/api/games/${sessionId}`, {
        params: playerName ? { player_name: playerName } : {}
      })
      console.log('Game state response:', response.data)
      setGameState(response.data)
      console.log('Game state set to:', response.data)
      if (!selectedPlayer && response.data.players.length > 0) {
        console.log('Setting selected player to:', response.data.players[0])
        setSelectedPlayer(response.data.players[0])
      }
    } catch (error: any) {
      console.error('Failed to load game state:', error)
      console.error('Error details:', error.response?.data, error.message, error.code)
    }
  }

  const takeAction = async (playerName: string, action: string) => {
    console.log('Starting takeAction, setting loading to true')
    setLoading(true)

    // Safety timeout to ensure loading is cleared
    const loadingTimeout = setTimeout(() => {
      console.warn('Loading timeout reached, forcing loading to false')
      setLoading(false)
    }, 15000) // 15 seconds

    try {
      console.log('Taking action:', { playerName, action, sessionId })
      const response = await axios.post(`http://localhost:8000/api/games/${sessionId}/actions`, {
        player_name: playerName,
        action: action
      }, { timeout: 10000 })
      console.log('Action response:', response.data)

      // Update local state immediately with response data
      console.log('Updating game state with action response')
      setGameState(prevState => {
        if (!prevState) return null
        return {
          ...prevState,
          current_player: response.data.current_player,
          turn: response.data.turn
        }
      })

      // If the action succeeded and we're still viewing the same player,
      // but it's no longer their turn, switch to current player view
      if (response.data.current_player && response.data.current_player !== selectedPlayer) {
        console.log('Switching perspective to current player:', response.data.current_player)
        setSelectedPlayer(response.data.current_player)
      } else {
        console.log('No perspective switch needed')
      }

      // Also reload game state in background for any other updates
      loadGameState().catch(err => console.warn('Background loadGameState failed:', err))

      // Trigger log refresh to show new activity
      setLogRefreshTrigger(prev => prev + 1)
    } catch (error: any) {
      console.error('Failed to take action:', error)
      console.error('Error details:', error.response?.data, error.message, error.code)
      if (error.code === 'ERR_NETWORK' || error.message.includes('CORS')) {
        alert('Network error - please check if backend is running on port 8000')
      } else {
        alert(`Failed to take action: ${error.message}`)
      }
    } finally {
      clearTimeout(loadingTimeout)
      console.log('Setting loading to false')
      setLoading(false)
    }
  }

  const challengeRuling = async (challengeDescription: string) => {
    try {
      await axios.post(`http://localhost:8000/api/games/${sessionId}/challenge`, {
        player_name: selectedPlayer,
        challenge_description: challengeDescription
      })
      await loadGameState(selectedPlayer || undefined)
      // Trigger log refresh after challenging ruling
      setLogRefreshTrigger(prev => prev + 1)
    } catch (error) {
      console.error('Failed to challenge ruling:', error)
    }
  }

  const currentPerspective = selectedPlayer ? selectedPlayer.toLowerCase() as keyof typeof perspectives : 'gm'
  const perspectiveConfig = getPerspectiveConfig(currentPerspective)

  if (!gameState) {
    return (
      <div className="fixed inset-0 bg-background-deep flex items-center justify-center">
        {/* Ambient background effects */}
        <div className="gradient-arcane fixed inset-0 opacity-30 pointer-events-none" />
        <div className="gradient-mythic fixed inset-0 opacity-20 pointer-events-none" />

        <motion.div
          className="text-center z-10"
          {...animations.fadeIn}
        >
          <div className="w-16 h-16 bg-accent-primary/20 rounded-full flex items-center justify-center mx-auto mb-6">
            <div className="w-8 h-8 border-4 border-accent-primary border-t-transparent rounded-full animate-spin" />
          </div>
          <h2 className="text-2xl font-semibold text-text-primary mb-2">
            Initializing Quantum Realm
          </h2>
          <p className="text-text-secondary">Summoning agents and weaving narratives...</p>
        </motion.div>
      </div>
    )
  }

  return (
    <div className="fixed inset-0 bg-background-deep text-text-primary font-sans flex flex-col">
      {/* Ambient background effects */}
      <div className="fixed inset-0 gradient-arcane opacity-20 pointer-events-none" />
      <div className="fixed inset-0 gradient-mythic opacity-15 pointer-events-none" />

      {/* Perspective Transition Overlay */}
      <AnimatePresence>
        {perspectiveTransition.active && perspectiveTransition.from && perspectiveTransition.to && (
          <motion.div
            className="fixed inset-0 z-40 pointer-events-none"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
          >
            <motion.div
              className="absolute inset-0 bg-gradient-to-r from-transparent via-white/10 to-transparent"
              animate={{ x: ['-100%', '100%'] }}
              transition={{ duration: 1, ease: "easeInOut" }}
            />
            <div className="absolute top-24 left-1/2 transform -translate-x-1/2">
              <motion.div
                className="bg-background-surface/90 backdrop-blur-md border border-accent-primary/50 rounded-lg px-4 py-2 shadow-lg"
                initial={{ scale: 0, opacity: 0 }}
                animate={{ scale: 1, opacity: 1 }}
                exit={{ scale: 0, opacity: 0 }}
                transition={{ type: "spring", stiffness: 300, damping: 25 }}
              >
                <motion.p
                  className="text-accent-primary font-semibold text-sm text-center"
                  animate={{ scale: [1, 1.05, 1] }}
                  transition={{ duration: 0.5, repeat: 2 }}
                >
                  🔄 Switching to {perspectiveTransition.to}'s view
                </motion.p>
              </motion.div>
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Success Celebration Overlay */}
      <AnimatePresence>
        {logRefreshTrigger > 0 && !isTransitioning && (
          <motion.div
            className="fixed inset-0 z-30 pointer-events-none"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
          >
            <motion.div
              className="absolute top-1/2 left-1/2 transform -translate-x-1/2 -translate-y-1/2"
              initial={{ scale: 0, opacity: 0 }}
              animate={{
                scale: [0, 1.5, 0],
                opacity: [0, 1, 0]
              }}
              transition={{ duration: 1.5, ease: "easeOut" }}
            >
              <div className="text-center">
                <motion.div
                  className="text-6xl mb-4"
                  animate={{
                    rotate: [0, 360],
                    scale: [1, 1.2, 1]
                  }}
                  transition={{ duration: 1 }}
                >
                  ✨
                </motion.div>
                <motion.div
                  className="text-2xl font-bold text-accent-primary"
                  initial={{ y: 20, opacity: 0 }}
                  animate={{ y: 0, opacity: 1 }}
                  transition={{ delay: 0.5 }}
                >
                  Action Cast!
                </motion.div>
              </div>
            </motion.div>

            {/* Floating celebration particles */}
            {[...Array(8)].map((_, i) => (
              <motion.div
                key={i}
                className="absolute text-2xl"
                initial={{
                  x: '50vw',
                  y: '50vh',
                  opacity: 0,
                  scale: 0
                }}
                animate={{
                  x: `${40 + Math.random() * 20}vw`,
                  y: `${30 + Math.random() * 40}vh`,
                  opacity: [0, 1, 0],
                  scale: [0, 1, 0],
                  rotate: [0, 360]
                }}
                transition={{
                  duration: 2,
                  delay: i * 0.1,
                  ease: "easeOut"
                }}
              >
                {['✨', '⭐', '💫', '🎉', '🎊'][Math.floor(Math.random() * 5)]}
              </motion.div>
            ))}
          </motion.div>
        )}
      </AnimatePresence>

      {/* Turn Transition Overlay */}
      <AnimatePresence>
        {isTransitioning && (
          <motion.div
            className="fixed inset-0 z-50 pointer-events-none"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
          >
            {/* Dramatic Background Flash */}
            <motion.div
              className="absolute inset-0 bg-gradient-to-br from-accent-primary/20 via-accent-secondary/20 to-accent-primary/20"
              initial={{ opacity: 0, scale: 0.8 }}
              animate={{
                opacity: [0, 0.8, 0],
                scale: [0.8, 1.2, 1.5]
              }}
              transition={{ duration: 2 }}
            />

            {/* Central Transition Message */}
            <div className="absolute inset-0 flex items-center justify-center">
              <motion.div
                className="bg-background-surface/95 backdrop-blur-md border border-accent-primary/50 rounded-2xl p-8 shadow-2xl"
                initial={{ scale: 0, rotate: -10 }}
                animate={{
                  scale: [0, 1.1, 1],
                  rotate: [0, 5, 0]
                }}
                transition={{
                  duration: 0.8,
                  type: "spring",
                  stiffness: 200,
                  damping: 20
                }}
              >
                <motion.div
                  className="text-center"
                  animate={{ scale: [1, 1.05, 1] }}
                  transition={{ duration: 1.5, repeat: Infinity, ease: "easeInOut" }}
                >
                  <motion.div
                    className="text-6xl mb-4"
                    animate={{
                      rotate: [0, -5, 5, 0],
                      scale: [1, 1.1, 1]
                    }}
                    transition={{ duration: 2, repeat: Infinity }}
                  >
                    ⚔️
                  </motion.div>
                  <motion.h2
                    className="text-2xl font-bold text-accent-primary mb-2"
                    animate={{ textShadow: [
                      "0 0 0px rgba(59, 130, 246, 0)",
                      "0 0 20px rgba(59, 130, 246, 0.5)",
                      "0 0 0px rgba(59, 130, 246, 0)"
                    ]}}
                    transition={{ duration: 1.5, repeat: Infinity }}
                  >
                    TURN TRANSITION
                  </motion.h2>
                  <motion.p
                    className="text-lg text-text-primary font-semibold"
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ delay: 0.5 }}
                  >
                    {transitionMessage}
                  </motion.p>
                  <motion.div
                    className="mt-4 flex justify-center gap-2"
                    initial={{ opacity: 0 }}
                    animate={{ opacity: 1 }}
                    transition={{ delay: 1 }}
                  >
                    {['🔮', '✨', '⚡', '💫'].map((emoji, index) => (
                      <motion.span
                        key={emoji}
                        className="text-2xl"
                        animate={{
                          y: [0, -15, 0],
                          rotate: [0, 360, 0]
                        }}
                        transition={{
                          duration: 2,
                          delay: index * 0.2,
                          repeat: Infinity,
                          ease: "easeInOut"
                        }}
                      >
                        {emoji}
                      </motion.span>
                    ))}
                  </motion.div>
                </motion.div>
              </motion.div>
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Header with Animated Arcane Background */}
      <motion.header
        className="relative z-10 bg-background-surface/90 backdrop-blur-md border-b border-border-primary overflow-hidden flex-shrink-0"
        {...animations.slideUp}
      >
        {/* Subtle animated gradient background */}
        <div className="absolute inset-0 opacity-30">
          <div className="absolute inset-0 bg-gradient-to-r from-accent-primary/10 via-accent-secondary/10 to-accent-primary/10 animate-gradient-shift" />
        </div>
        <div className="px-6 py-4">
          <div className="flex items-center justify-between">
            {/* Left side - Title and session info */}
            <div className="flex items-center gap-6">
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 bg-accent-primary rounded-lg flex items-center justify-center">
                  <span className="text-xl">{perspectives.gm.emoji}</span>
                </div>
                <div>
                  <h1 className="text-xl font-semibold text-text-primary flex items-center gap-2">
                    Neural Command Center ⚡
                  </h1>
                  <div className="flex items-center gap-6 text-sm text-text-secondary">
                    <motion.span
                      animate={{ opacity: [0.7, 1, 0.7] }}
                      transition={{ duration: 2, repeat: Infinity }}
                    >
                      Session: {sessionId.slice(-8)}
                    </motion.span>
                    <motion.div
                      className="flex items-center gap-2"
                      animate={{ scale: [1, 1.05, 1] }}
                      transition={{ duration: 3, repeat: Infinity }}
                    >
                      <span>Turn: {gameState.turn}</span>
                      <motion.span
                        className="text-accent-secondary font-bold"
                        animate={{ rotate: [0, 360] }}
                        transition={{ duration: 10, repeat: Infinity, ease: "linear" }}
                      >
                        🔄
                      </motion.span>
                    </motion.div>
                    <motion.div
                      className="flex items-center gap-2 bg-accent-primary/10 px-3 py-1 rounded-full border border-accent-primary/30"
                      animate={{
                        boxShadow: [
                          "0 0 0 0 rgba(59, 130, 246, 0.4)",
                          "0 0 0 6px rgba(59, 130, 246, 0)",
                          "0 0 0 0 rgba(59, 130, 246, 0.4)"
                        ]
                      }}
                      transition={{ duration: 3, repeat: Infinity }}
                    >
                      <motion.div
                        className="w-2 h-2 bg-accent-primary rounded-full"
                        animate={{ opacity: [0.4, 1, 0.4] }}
                        transition={{ duration: 1.5, repeat: Infinity }}
                      />
                      <span className="text-accent-primary font-bold text-xs">LIVE SESSION</span>
                    </motion.div>
                  </div>
                </div>
              </div>
            </div>

            {/* Right side - Controls */}
            <div className="flex items-center gap-4">
              {/* Perspective Badge with Animated Glow */}
              <div className="relative">
                <motion.div
                  className="perspective-badge"
                  animate={{
                    boxShadow: [
                      `0 0 0 0 ${perspectiveConfig.color}40`,
                      `0 0 0 6px ${perspectiveConfig.color}00`,
                      `0 0 0 0 ${perspectiveConfig.color}40`
                    ]
                  }}
                  transition={{
                    duration: 2,
                    repeat: Infinity,
                    ease: "easeInOut"
                  }}
                >
                  <motion.button
                    onClick={() => setShowPerspectiveDropdown(!showPerspectiveDropdown)}
                    className={cn(
                      "flex items-center gap-3 px-4 py-2 rounded-lg border-2 transition-all duration-200 relative overflow-hidden",
                      `bg-${perspectiveConfig.color}/10 border-${perspectiveConfig.color}/60 hover:bg-${perspectiveConfig.color}/20`,
                      "hover:shadow-lg hover:shadow-current"
                    )}
                    whileHover={{ scale: 1.05, y: -1 }}
                    whileTap={{ scale: 0.95 }}
                  >
                    {/* Subtle shimmer effect */}
                    <div className="absolute inset-0 bg-gradient-to-r from-transparent via-white/5 to-transparent -translate-x-full animate-shimmer" />

                    <span className="text-xl relative z-10">{perspectiveConfig.emoji}</span>
                    <div className="relative z-10">
                      <span className="text-sm text-text-muted">Viewing as</span>
                      <span className={`block font-semibold text-${perspectiveConfig.color}`}>
                        {perspectiveConfig.label}
                      </span>
                    </div>
                    <ChevronDown className={`w-4 h-4 text-${perspectiveConfig.color} relative z-10`} />
                  </motion.button>
                </motion.div>

                <AnimatePresence>
                  {showPerspectiveDropdown && (
                    <motion.div
                      className="absolute top-full right-0 mt-2 w-56 bg-background-elevated border border-border-primary rounded-lg shadow-xl z-50"
                      initial={{ opacity: 0, y: -10 }}
                      animate={{ opacity: 1, y: 0 }}
                      exit={{ opacity: 0, y: -10 }}
                    >
                      <div className="p-2">
                        {/* GM View */}
                        <button
                          onClick={() => {
                            playUISound('transition')
                            setSelectedPlayer(null)
                            loadGameState()
                            setShowPerspectiveDropdown(false)
                          }}
                          className={cn(
                            "w-full flex items-center gap-3 px-3 py-2 rounded-md text-left transition-colors",
                            !selectedPlayer
                              ? "bg-accent-primary/20 text-accent-primary"
                              : "hover:bg-background-surface text-text-secondary"
                          )}
                        >
                          <span className="text-lg">{perspectives.gm.emoji}</span>
                          <div>
                            <div className="font-medium">{perspectives.gm.label}</div>
                            <div className="text-xs text-text-muted">{perspectives.gm.description}</div>
                          </div>
                        </button>

                        {/* Player Views */}
                        {gameState.players.map((player, index) => {
                          const playerKey = player.toLowerCase() as keyof typeof perspectives
                          const config = perspectives[playerKey] || perspectives.throg
                          const isCurrentPlayer = gameState.current_player === player
                          const isSelected = selectedPlayer === player

                          return (
                            <motion.button
                              key={player}
                              onClick={() => {
                                playUISound('transition')
                                setSelectedPlayer(player)
                                loadGameState(player)
                                setShowPerspectiveDropdown(false)
                              }}
                              className={cn(
                                "w-full flex items-center gap-3 px-3 py-2 rounded-md text-left transition-all duration-200 relative overflow-hidden",
                                isSelected
                                  ? `bg-${config.color}/20 text-${config.color} shadow-lg`
                                  : "hover:bg-background-surface text-text-secondary hover:shadow-md"
                              )}
                              whileHover={{
                                scale: 1.02,
                                x: 5
                              }}
                              whileTap={{ scale: 0.98 }}
                              initial={{ opacity: 0, x: -20 }}
                              animate={{ opacity: 1, x: 0 }}
                              transition={{ delay: index * 0.1 }}
                            >
                              {/* Subtle animated background */}
                              {isSelected && (
                                <motion.div
                                  className="absolute inset-0 opacity-20"
                                  animate={{
                                    background: [
                                      `linear-gradient(45deg, ${config.color}20, transparent)`,
                                      `linear-gradient(45deg, transparent, ${config.color}20)`,
                                      `linear-gradient(45deg, ${config.color}20, transparent)`
                                    ]
                                  }}
                                  transition={{ duration: 3, repeat: Infinity }}
                                />
                              )}

                              <motion.span
                                className="text-lg relative z-10"
                                animate={isCurrentPlayer ? {
                                  scale: [1, 1.2, 1],
                                  rotate: [0, -10, 10, 0]
                                } : {}}
                                transition={{ duration: 2, repeat: isCurrentPlayer ? Infinity : 0, repeatDelay: 3 }}
                              >
                                {config.emoji}
                              </motion.span>
                              <div className="relative z-10">
                                <div className="font-medium flex items-center gap-2">
                                  {config.label}
                                  {isCurrentPlayer && (
                                    <motion.span
                                      className="text-xs bg-accent-secondary/20 text-accent-secondary px-2 py-1 rounded-full border border-accent-secondary/30"
                                      animate={{ opacity: [0.7, 1, 0.7] }}
                                      transition={{ duration: 1.5, repeat: Infinity }}
                                    >
                                      ACTIVE
                                    </motion.span>
                                  )}
                                </div>
                                <div className="text-xs text-text-muted">{config.description}</div>
                              </div>
                            </motion.button>
                          )
                        })}
                      </div>
                    </motion.div>
                  )}
                </AnimatePresence>
              </div>

              {/* Tab Navigation */}
              <nav className="flex bg-background-elevated rounded-lg p-1 border border-border-secondary">
                {[
                  { id: 'game', label: 'Adventure', icon: Eye },
                  { id: 'challenges', label: 'Challenges', icon: Zap }
                ].map(({ id, label, icon: Icon }) => (
                  <motion.button
                    key={id}
                    onClick={() => setActiveTab(id as any)}
                    className={cn(
                      "flex items-center gap-2 px-4 py-2 rounded-md text-sm font-medium transition-all duration-200",
                      activeTab === id
                        ? "bg-accent-primary text-text-primary shadow-lg"
                        : "text-text-secondary hover:text-text-primary hover:bg-background-surface"
                    )}
                    whileHover={{ scale: 1.05 }}
                    whileTap={{ scale: 0.95 }}
                  >
                    <Icon className="w-4 h-4" />
                    {label}
                  </motion.button>
                ))}
              </nav>

              {/* Action Buttons */}
              <div className="flex items-center gap-2">
                <motion.button
                  onClick={() => {
                    playUISound('click')
                    loadGameState(selectedPlayer || undefined)
                  }}
                  className="p-2 bg-background-elevated hover:bg-background-surface border border-border-secondary rounded-lg transition-colors"
                  disabled={loading}
                  whileHover={{ scale: 1.05 }}
                  whileTap={{ scale: 0.95 }}
                >
                  <RefreshCw className={`w-5 h-5 text-text-secondary ${loading ? 'animate-spin' : ''}`} />
                </motion.button>

                <motion.button
                  onClick={() => {
                    playUISound('error')
                    onReset()
                  }}
                  className="px-4 py-2 bg-status-error hover:bg-status-error/80 text-text-primary rounded-lg font-medium transition-colors"
                  whileHover={{ scale: 1.05 }}
                  whileTap={{ scale: 0.95 }}
                >
                  End Session
                </motion.button>
              </div>
            </div>
          </div>
        </div>
      </motion.header>

      {/* Main Content - Three Section Layout with Collapsible Sidebar */}
      <main className="relative z-10 flex-1 overflow-hidden">
        <div className="flex h-full">
          {/* Left Sidebar - Character Sheet (Collapsible on Hover) */}
          <div
            className="relative"
            onMouseEnter={() => setShowSidebar(true)}
            onMouseLeave={() => setShowSidebar(false)}
          >
            <AnimatePresence>
              {showSidebar && (
                <motion.div
                  className="absolute left-0 top-0 h-full w-96 bg-background-surface/95 backdrop-blur-md border-r border-border-primary shadow-2xl z-20"
                  initial={{ x: -384, opacity: 0 }}
                  animate={{ x: 0, opacity: 1 }}
                  exit={{ x: -384, opacity: 0 }}
                  transition={{ type: "spring", stiffness: 300, damping: 30 }}
                >
                  <div className="h-full overflow-y-auto">
                    <div className="p-6 border-b border-border-primary bg-background-elevated/50">
                      <div className="flex items-center gap-3">
                        <div className="w-8 h-8 bg-accent-primary/20 rounded-lg flex items-center justify-center">
                          <User className="w-4 h-4 text-accent-primary" />
                        </div>
                        <div>
                          <h3 className="font-bold text-text-primary">Character Info</h3>
                          <p className="text-xs text-text-muted">Agent status & reasoning</p>
                        </div>
                      </div>
                    </div>
                    <div className="p-6">
                      <PlayerPanel
                        sessionId={sessionId}
                        selectedPlayer={selectedPlayer}
                        perspectiveConfig={perspectiveConfig}
                        onChallengeRuling={challengeRuling}
                      />
                    </div>
                  </div>
                </motion.div>
              )}
            </AnimatePresence>

            {/* Sidebar Toggle Indicator */}
            <motion.div
              className="absolute left-0 top-1/2 transform -translate-y-1/2 z-10 w-8 h-16 bg-background-surface/95 backdrop-blur-md border border-border-primary rounded-r-lg flex items-center justify-center cursor-pointer shadow-lg"
              whileHover={{ scale: 1.05 }}
              onMouseEnter={() => setShowSidebar(true)}
            >
              <motion.div
                animate={{ x: showSidebar ? 2 : 0 }}
                transition={{ type: "spring", stiffness: 400, damping: 25 }}
              >
                <ChevronDown className="w-4 h-4 text-accent-primary rotate-90" />
              </motion.div>
            </motion.div>
          </div>

          {/* Main Game Area - Enhanced */}
          <div className="flex-1 overflow-y-auto">
            <div className="max-w-5xl mx-auto p-8 space-y-10">
              <AnimatePresence mode="wait">
                {activeTab === 'game' && (
                  <motion.div
                    key="game"
                    className="space-y-8"
                    {...animations.fadeIn}
                  >
                    {/* Narrative Scene */}
                    <GameScene
                      sessionId={sessionId}
                      sceneDescription={gameState.scene_description}
                      currentPlayer={gameState.current_player}
                      selectedPlayer={selectedPlayer}
                      perspectiveConfig={perspectiveConfig}
                      onTakeAction={takeAction}
                      loading={loading}
                    />
                  </motion.div>
                )}

                {activeTab === 'challenges' && (
                  <motion.div key="challenges" {...animations.fadeIn}>
                    <ChallengeDemo sessionId={sessionId} selectedPlayer={selectedPlayer} />
                  </motion.div>
                )}
              </AnimatePresence>
            </div>
          </div>

          {/* Right Sidebar - Activity Log - Full Height */}
          <div className="w-80 min-w-80 border-l border-border-primary bg-background-surface/50 backdrop-blur-sm flex flex-col h-full">
            <div className="p-4 border-b border-border-primary bg-background-elevated/50 flex-shrink-0">
              <div className="flex items-center gap-3">
                <div className="w-8 h-8 bg-gradient-to-br from-accent-secondary to-status-warning rounded-lg flex items-center justify-center">
                  <Terminal className="w-4 h-4 text-text-primary" />
                </div>
                <div>
                  <h3 className="font-bold text-text-primary">Activity Log</h3>
                  <p className="text-xs text-text-muted">System diagnostics</p>
                </div>
                <div className="ml-auto text-xs text-text-muted bg-background-surface/50 px-2 py-1 rounded">
                  {sessionId.slice(-6)}
                </div>
              </div>
            </div>

            <div className="flex-1 overflow-y-auto scrollbar-thin scrollbar-thumb-accent-secondary/30 scrollbar-track-background-surface">
              <LogViewer sessionId={sessionId} compact={true} refreshTrigger={logRefreshTrigger} />
            </div>
          </div>
        </div>
      </main>
    </div>
  )
}
