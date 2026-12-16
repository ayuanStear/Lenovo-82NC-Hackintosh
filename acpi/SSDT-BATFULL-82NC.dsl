/*
 * Lenovo 82NC (PNP0C0A device \_SB.PC00.LPCB.H_EC.BAT1)
 * Reports the battery as full when its EC stops charging just short of the
 * last full capacity on AC, so macOS does not dark-wake every few minutes.
 * Requires OpenCore DSDT patch: _BST -> XBST at the BAT1 method only.
 * Based on labrouss/S0ixStandby acpi/SSDT-BATFULL.dsl (BSD-3-Clause).
 */
DefinitionBlock ("", "SSDT", 2, "S0IX", "BATFULL", 0x00000001)
{
    External (_SB_.PC00.LPCB.H_EC.BAT1, DeviceObj)
    External (_SB_.PC00.LPCB.H_EC.BAT1.XBST, MethodObj)
    External (_SB_.PC00.LPCB.H_EC.BAT1._BIF, MethodObj)

    Scope (\_SB.PC00.LPCB.H_EC.BAT1)
    {
        Name (FBST, Package (0x04) { Zero, Zero, Zero, Zero })

        Method (_BST, 0, Serialized)  // _BST: Battery Status
        {
            Local0 = XBST ()
            If (!_OSI ("Darwin"))
            {
                Return (Local0)
            }

            Local1 = DerefOf (Local0 [Zero])        // state
            If ((Local1 & 0x03))                    // charging or discharging
            {
                Return (Local0)
            }

            Local2 = DerefOf (Local0 [0x02])        // remaining capacity
            Local3 = _BIF ()                        // 82NC has _BIF, not _BIX
            Local4 = DerefOf (Local3 [0x02])        // _BIF[2]: last full charge capacity
            If (((Local2 == Zero) || (Local2 >= 0x7FFFFFFF) ||
                 (Local4 == Zero) || (Local4 >= 0x7FFFFFFF) ||
                 (Local2 >= Local4)))
            {
                Return (Local0)
            }

            // Within 3 % of full and not charging on its own: report full.
            If (((Local2 * 0x64) >= (Local4 * 0x61)))
            {
                FBST [Zero] = Local1
                FBST [One] = DerefOf (Local0 [One])
                FBST [0x02] = Local4
                FBST [0x03] = DerefOf (Local0 [0x03])
                Return (FBST)
            }

            Return (Local0)
        }
    }
}
