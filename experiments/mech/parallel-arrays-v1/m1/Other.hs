{-# LANGUAGE TypeOperators #-}
-- CPU-only driver for the CFAL Flash_custom and MG modules.
module Main where

import Control.DeepSeq (NFData, force)
import Control.Exception (evaluate)
import qualified Data.Array.Accelerate as A
import Data.Array.Accelerate (Z(..), (:.)(..))
import qualified Data.Array.Accelerate.LLVM.Native as CPU
import qualified Data.ByteString as BS
import Data.ByteString.Unsafe (unsafeUseAsCString)
import Foreign.Ptr (castPtr)
import Foreign.Storable (peekElemOff)
import GHC.Clock (getMonotonicTimeNSec)
import System.Environment (getArgs)
import System.IO (stderr, hPutStrLn)
import qualified Flash_custom as F
import qualified MG

-- Use different inputs for JIT warmup and the timed call.
{-# NOINLINE measure #-}
measure :: (NFData a, NFData b) => (a -> b) -> a -> a -> IO b
measure run small full = do
  _ <- evaluate (force (run small))
  input <- evaluate (force full)
  before <- getMonotonicTimeNSec
  out <- evaluate (force (run input))
  after <- getMonotonicTimeNSec
  hPutStrLn stderr ("elapsed " ++ show (fromIntegral (after-before) / 1e9 :: Double) ++ " s")
  return out

attention :: Int -> Int -> IO ()
attention d n = do
  let uniform h = let m = A.fromFunction (Z :. h :. d) (const (1 :: Float)) in (m, m, m)
  result <- measure (CPU.runN F.flashAttention) (uniform 256) (uniform n)
  let xs = A.toList result
  if length xs /= n*d then fail "output length" else
    putStrLn ("errors " ++ show (length (filter (/= 1) xs)))

loadCube :: FilePath -> IO (A.Array A.DIM3 Double)
loadCube path = do
  bytes <- BS.readFile path
  let n = 256 :: Int
  if BS.length bytes /= 8*n*n*n then fail "input length" else
    unsafeUseAsCString bytes $ \ptr ->
      A.fromFunctionM (Z :. n :. n :. n) $ \(Z :. z :. y :. x) ->
        peekElemOff (castPtr ptr) ((z*n + y)*n + x)

grid :: String -> FilePath -> IO ()
grid name path = do
  rhs <- loadCube path
  let n = 256 :: Int
      (steps, weights) = if name == "A" then (4, (-3/8, 1/32, -1/64, 0))
                                         else (20, (-3/17, 1/33, -1/61, 0))
      initial = A.generate (A.Z_ A.::. A.constant n A.::. A.constant n A.::. A.constant n) (const 0)
      apply (A.T2 k v) = MG.mg n weights k v initial
      input k = (A.fromList Z [k], rhs)
  out <- measure (CPU.runN apply) (input 1) (input steps)
  print (head (A.toList out))

main :: IO ()
main = do
  [x,y] <- getArgs
  if x == "A" || x == "B" then grid x y else attention (read x) (read y)
