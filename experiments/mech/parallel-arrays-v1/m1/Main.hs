-- CPU timing adapter for CFAL's NBody, Input and Physics modules.
module Main where

import Control.DeepSeq (force)
import Control.Exception (evaluate)
import Data.Array.Accelerate (fromList, toList, Z(..))
import qualified Data.Array.Accelerate.LLVM.Native as CPU
import GHC.Clock (getMonotonicTimeNSec)
import NBody (nbody)
import Physics (Body(..), Vec(..))
import System.Environment (getArgs)
import System.IO (stderr, hPutStrLn)

main :: IO ()
main = do
  [nText, kText] <- getArgs
  let n = read nText :: Int
      k = read kText :: Int
      solve = CPU.runN nbody
      invoke steps = evaluate (force (solve (fromList Z [0.1]) (fromList Z [n]) (fromList Z [steps])))
  _ <- invoke 1
  before <- getMonotonicTimeNSec
  bodies <- invoke k
  after <- getMonotonicTimeNSec
  hPutStrLn stderr ("elapsed " ++ show (fromIntegral (after-before) / 1e9 :: Double) ++ " s")
  mapM_ (\(Body_ (Vec_ x y z) _ _) -> putStrLn (unwords (map show [x,y,z]))) (toList bodies)
