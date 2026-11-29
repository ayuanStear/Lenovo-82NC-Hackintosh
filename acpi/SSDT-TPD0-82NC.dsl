DefinitionBlock ("", "SSDT", 2, "LENOVO", "TPD082NC", 0x00000000)
{
    External (_SB.PC00.I2C1.TPD0, DeviceObj)
    External (_SB.PC00.I2C1.TPD0.SBFB, BuffObj)
    External (_SB.PC00.I2C1.TPD0.XCRS, MethodObj)

    Scope (\_SB.PC00.I2C1.TPD0)
    {
        Method (_CRS, 0, NotSerialized)
        {
            If (_OSI ("Darwin"))
            {
                // VoodooI2CHID polls the touchpad while I2C1 uses its PCI interrupt.
                Return (SBFB)
            }

            Return (XCRS ())
        }
    }
}
